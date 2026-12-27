import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif
#if canImport(CryptoKit)
import CryptoKit
#endif

/// What went wrong, in the words the app shows
public struct SpotifyProblem: Error, Equatable, Sendable {
    public enum Kind: Sendable { case network, signInAgain, notAllowed, wrongClientID }
    public var kind: Kind, message: String
    static let offline = Self(kind: .network, message: "Can’t reach Spotify. Check your connection and try again.")
    static let busy = Self(kind: .network, message: "Spotify is asking for a short break. Try again in a minute.")
    static let broken = Self(kind: .network, message: "Spotify is not responding properly. Try again in a minute.")
    static let expired = Self(kind: .signInAgain, message: "Your Spotify sign-in has expired. Connect again to carry on.")
    static let guestList = Self(kind: .notAllowed, message: "This Spotify account isn’t on the app’s guest list. Its owner can add it in the Spotify dashboard.")
    static let premium = Self(kind: .notAllowed, message: "Spotify needs the owner of this app to have Premium.")
    static let client = Self(kind: .wrongClientID, message: "Spotify doesn’t recognize this Client ID.")
}

public struct SpotifyToken: Codable, Equatable, Sendable {
    public var access, refresh: String, until: Date
    public init(access: String, refresh: String, until: Date) { (self.access, self.refresh, self.until) = (access, refresh, until) }
}

/// One sign-in attempt. Open `page` in ASWebAuthenticationSession and give what comes back to `code(from:)`.
public struct SpotifySignIn: Sendable {
    public let verifier, state, clientID, redirect: String, challenge: String

    init(clientID: String, redirect: String, verifier: String, state: String, sha256: (Data) -> Data) {
        (self.clientID, self.redirect, self.verifier, self.state) = (clientID, redirect, verifier, state); challenge = Self.web64(sha256(Data(verifier.utf8)))
    }
    #if canImport(CryptoKit)
    public init(clientID: String, redirect: String) {
        func random(_ n: Int) -> String { var g = SystemRandomNumberGenerator(); return Self.web64(Data((0 ..< n).map { _ in UInt8.random(in: 0 ... 255, using: &g) })) }
        self.init(clientID: clientID, redirect: redirect, verifier: random(48), state: random(16)) { Data(SHA256.hash(data: $0)) }
    }
    #endif
    static func web64(_ d: Data) -> String { d.base64EncodedString().replacingOccurrences(of: "+", with: "-").replacingOccurrences(of: "/", with: "_").replacingOccurrences(of: "=", with: "") }

    public var page: URL {
        var u = URLComponents(string: "https://accounts.spotify.com/authorize")!
        u.queryItems = ["client_id": clientID, "response_type": "code", "redirect_uri": redirect, "scope": "user-top-read", "state": state, "code_challenge_method": "S256", "code_challenge": challenge].sorted { $0.key < $1.key }.map { URLQueryItem(name: $0.key, value: $0.value) }
        return u.url!
    }
    public func code(from url: URL) throws -> String {
        let items = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems ?? []; func value(_ n: String) -> String? { items.first { $0.name == n }?.value }
        if let error = value("error") { throw SpotifyProblem(kind: .signInAgain, message: error == "access_denied" ? "Spotify wasn’t connected. You can try again whenever you like." : "Spotify stopped the sign-in. Try connecting again.") }
        guard value("state") == state, let code = value("code") else { throw SpotifyProblem(kind: .signInAgain, message: "That sign-in didn’t finish. Tap Connect to try once more.") }
        return code
    }
}

/// Talks to Spotify. Keep the token in the Keychain through `save`; this type never writes it anywhere else.
public actor Spotify {
    public typealias Fetch = @Sendable (URLRequest) async throws -> (Data, Int)
    public enum Period: String, CaseIterable, Codable, Sendable { case month = "short_term", halfYear = "medium_term", year = "long_term" }

    private let clientID: String, fetch: Fetch, save: @Sendable (SpotifyToken?) -> Void, now: @Sendable () -> Date
    private var token: SpotifyToken?, renewing: Task<SpotifyToken, Error>?

    public init(clientID: String, token: SpotifyToken?, save: @escaping @Sendable (SpotifyToken?) -> Void, now: @escaping @Sendable () -> Date = { Date() }, fetch: @escaping Fetch) {
        (self.clientID, self.token, self.save, self.now, self.fetch) = (clientID, token, save, now, fetch)
    }
    public var isConnected: Bool { token != nil }
    public func finish(_ signIn: SpotifySignIn, with url: URL) async throws {
        let code = try signIn.code(from: url)
        keep(try await Self.ask(["grant_type": "authorization_code", "code": code, "redirect_uri": signIn.redirect, "code_verifier": signIn.verifier], clientID, old: nil, fetch, now()))
    }
    public func disconnect() { renewing?.cancel(); renewing = nil; keep(nil) }
    private func keep(_ t: SpotifyToken?) { token = t; save(t) }

    /// Albums for a period, best first. Later pages may fail; the first may not.
    public func albums(_ period: Period) async throws -> [Album] {
        var next = URL(string: "https://api.spotify.com/v1/me/top/tracks?limit=50&time_range=" + period.rawValue), tracks: [Track?] = [], page = 0
        while let url = next, page < 4 {
            do {
                let got = try JSONDecoder().decode(Page.self, from: try await get(url)); tracks += got.items.map(\.value)
                next = got.next.flatMap { $0.hasPrefix("https://api.spotify.com/") ? URL(string: $0) : nil }
            } catch let e as SpotifyProblem { if page == 0 || e.kind == .signInAgain { throw e }; break } catch { if error is CancellationError { throw error }; if page == 0 { throw SpotifyProblem.broken }; break }
            page += 1
        }
        return Self.rank(tracks)
    }

    private func get(_ url: URL, again: Bool = false) async throws -> Data {
        guard let held = token else { throw SpotifyProblem.expired }
        let t = now() > held.until ? try await renew(held) : held
        var r = URLRequest(url: url, timeoutInterval: 12); r.setValue("Bearer " + t.access, forHTTPHeaderField: "Authorization")
        let (data, status) = try await Self.send(r, fetch)
        switch status {
        case 200 ..< 300: return data
        case 401:
            if again { keep(nil); throw SpotifyProblem.expired }
            // Another request may have renewed it while this one was on its way.
            if let current = token, current.access == t.access { _ = try await renew(current) }
            return try await get(url, again: true)
        case 403: throw String(decoding: data, as: UTF8.self).lowercased().contains("premium") ? SpotifyProblem.premium : .guestList
        case 429: throw SpotifyProblem.busy
        default: throw SpotifyProblem.broken
        }
    }
    /// Requests that run at the same time share one renewal, because Spotify may accept a refresh token only once.
    private func renew(_ old: SpotifyToken) async throws -> SpotifyToken {
        if let renewing { return try await renewing.value }
        let id = clientID, fetch = fetch, now = now()
        let task = Task { try await Self.ask(["grant_type": "refresh_token", "refresh_token": old.refresh], id, old: old, fetch, now) }; renewing = task
        do {
            let new = try await task.value; if renewing == task { renewing = nil }
            guard token != nil else { throw SpotifyProblem.expired }          // disconnected while waiting
            if token == old { keep(new) }; return new
        } catch { if renewing == task { renewing = nil }; if (error as? SpotifyProblem) == .expired, token == old { keep(nil) }; throw error }
    }
    private static func send(_ r: URLRequest, _ fetch: Fetch) async throws -> (Data, Int) { do { return try await fetch(r) } catch is CancellationError { throw CancellationError() } catch { throw SpotifyProblem.offline } }
    private static func ask(_ fields: [String: String], _ clientID: String, old: SpotifyToken?, _ fetch: Fetch, _ now: Date) async throws -> SpotifyToken {
        struct Reply: Decodable { var access_token, refresh_token, error: String?; var expires_in: Double? }
        var r = URLRequest(url: URL(string: "https://accounts.spotify.com/api/token")!, timeoutInterval: 12); r.httpMethod = "POST"; r.setValue("application/x-www-form-urlencoded", forHTTPHeaderField: "Content-Type")
        let plain = CharacterSet(charactersIn: "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
        r.httpBody = Data(fields.merging(["client_id": clientID]) { a, _ in a }.sorted { $0.key < $1.key }.map { $0.key + "=" + $0.value.addingPercentEncoding(withAllowedCharacters: plain)! }.joined(separator: "&").utf8)
        let (data, status) = try await send(r, fetch), j = try? JSONDecoder().decode(Reply.self, from: data)
        guard (200 ..< 300).contains(status), let access = j?.access_token, let refresh = j?.refresh_token ?? old?.refresh else {
            switch j?.error { case "invalid_client": throw SpotifyProblem.client; case "invalid_grant": throw SpotifyProblem.expired; default: throw SpotifyProblem.broken }
        }
        return SpotifyToken(access: access, refresh: refresh, until: now.addingTimeInterval((j?.expires_in ?? 3600) - 60))
    }

    // MARK: From tracks to albums

    struct Page: Decodable { var items: [Loose]; var next: String? }
    /// One odd track must not spoil the page.
    struct Loose: Decodable { var value: Track?; init(from d: Decoder) throws { value = try? Track(from: d) } }
    struct Track: Decodable { var album: Record?
        struct Record: Decodable { var name: String?; var artists: [Who]?; var album_type: String?; var images: [Picture]?; var external_urls: [String: String]? }
        struct Who: Decodable { var id, name: String? }
        struct Picture: Decodable { var url: String } }

    /// The name without "(Deluxe Edition)", "- 2011 Remaster" and the like
    static func plain(_ name: String) -> String {
        name.lowercased()
            .replacingOccurrences(of: #"\s*[(\[][^)\]]*(deluxe|edition|remaster|expanded|anniversary|bonus)[^)\]]*[)\]]"#, with: "", options: .regularExpression)
            .replacingOccurrences(of: #"\s+-\s+.*(remaster|deluxe|edition).*$"#, with: "", options: .regularExpression)
            .trimmingCharacters(in: .whitespacesAndNewlines)
    }
    /// Spotify has no list of top albums. Each top track gives its album points, more for a higher place.
    static func rank(_ tracks: [Track?]) -> [Album] {
        var found: [(album: Album, score: Double)] = [], place: [String: Int] = [:]
        for (i, track) in tracks.enumerated() {
            guard let a = track?.album, let cover = a.images?.first?.url, let name = a.name, !name.isEmpty else { continue }
            let lead = a.artists?.first, id = plain(name) + "|" + ([lead?.id, lead?.name].compactMap { $0 }.first { !$0.isEmpty } ?? ""), single = a.album_type == "single"
            let new = Album(id: id, name: name, artist: (a.artists ?? []).compactMap(\.name).joined(separator: ", "), isSingle: single, cover: URL(string: cover), link: a.external_urls?["spotify"].flatMap { URL(string: $0) })
            let k = place[id] ?? { found.append((new, 0)); place[id] = found.count - 1; return found.count - 1 }()
            if found[k].album.isSingle && !single { let artist = found[k].album.artist; found[k].album = new; found[k].album.artist = artist }
            found[k].score += 1 / (Double(i) + 4).squareRoot()
        }
        return found.stableSorted { $0.score > $1.score }.map(\.album)
    }
}
