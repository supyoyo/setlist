@preconcurrency import Foundation

public struct Album: Codable, Hashable, Identifiable, Sendable {
    /// The name without "Deluxe" and the like, and the first artist, so two editions count as one album
    public var id, name, artist: String
    public var isSingle: Bool
    public var cover, link: URL?
    public init(id: String, name: String, artist: String, isSingle: Bool = false, cover: URL? = nil, link: URL? = nil) {
        (self.id, self.name, self.artist, self.isSingle, self.cover, self.link) = (id, name, artist, isSingle, cover, link)
    }
    /// The 22 characters after /album/ in its Spotify link
    public var spotifyID: String? { guard let link, link.host == "open.spotify.com", link.pathComponents.count == 3, link.pathComponents[1] == "album" else { return nil }; return link.pathComponents[2] }
}

public enum CrateSize: Int, CaseIterable, Codable, Sendable { case six = 6, twelve = 12, twentyFour = 24
    /// How many forgotten favorites it may hold
    var forgotten: Int { switch self { case .six: 1; case .twelve: 3; case .twentyFour: 5 } } }

public enum Theme: String, CaseIterable, Codable, Sendable { case dark, warm, cool
    func score(_ c: CoverColor) -> Double {
        switch self { case .dark: -c.light; case .warm: c.chroma * cos((c.hue - 45) * .pi / 180); case .cool: c.chroma * cos((c.hue - 235) * .pi / 180) } } }

/// What Spotify gave for each period, best first. Give only albums whose cover has loaded and that the owner has not hidden.
public struct Listening: Sendable {
    public var chosen: [Album]            // the period the owner picked, in their own order
    public var month, halfYear, year: [Album]
    public init(chosen: [Album], month: [Album], halfYear: [Album], year: [Album]) { (self.chosen, self.month, self.halfYear, self.year) = (chosen, month, halfYear, year) }

    /// In the 25 most played of the year, and not in the last 4 weeks at all
    public var forgotten: [Album] {
        guard !month.isEmpty else { return [] }
        let recent = Set(month.map(\.id)); return year.prefix(25).filter { !recent.contains($0.id) && !$0.isSingle }
    }
}

public struct Crate: Equatable, Sendable {
    public var albums: [Album]
    /// Ids of the forgotten favorites among them
    public var forgotten: Set<String> = []
    public init(albums: [Album], forgotten: Set<String> = []) { (self.albums, self.forgotten) = (albums, forgotten) }

    /// Mostly the owner's top albums, with a few forgotten ones spread between them
    public static func top(_ listening: Listening, _ size: CrateSize, withForgotten: Bool = true) -> Crate {
        let top = listening.chosen, room = min(size.rawValue, top.count), pool = withForgotten ? listening.forgotten : []
        var old: [Album] = []
        for k in stride(from: min(size.forgotten, room / 4), to: 0, by: -1) {
            let first = Set(top.prefix(room - k).map(\.id)), found = pool.filter { !first.contains($0.id) }.prefix(k)
            if found.count >= k { old = Array(found); break }
        }
        var all = Array(top.prefix(room - old.count))
        for (i, a) in old.enumerated() { all.insert(a, at: min(all.count, Int((Double((i + 1) * room) / Double(old.count + 1) + 0.5).rounded(.down)))) }
        return Crate(albums: all, forgotten: Set(old.map(\.id)))
    }

    /// Covers that match a theme, the best match first, from everything the owner has played
    public static func themed(_ theme: Theme, _ listening: Listening, _ size: CrateSize, colors: [String: CoverColor]) -> Crate {
        var seen = Set<String>(); let all = (listening.chosen + listening.year + listening.month + listening.halfYear).filter { colors[$0.id] != nil && seen.insert($0.id).inserted }
        return Crate(albums: Array(all.stableSorted { theme.score(colors[$0.id]!) > theme.score(colors[$1.id]!) }.prefix(size.rawValue)))
    }

    /// How many of these were not in the crate that was saved last
    public func fresh(since saved: [String]) -> Int { albums.count == saved.count ? albums.filter { !saved.contains($0.id) }.count : 0 }
}

/// Spotify cannot show an earlier month again, so the app keeps a short note of each: the top 12 of the last 4 weeks.
public struct Months: Codable, Equatable, Sendable {
    public private(set) var crates: [String: [Album]] = [:]
    public init() {}
    public static func key(_ date: Date, calendar: Calendar = .current) -> String { let c = calendar.dateComponents([.year, .month], from: date); return String(format: "%04d-%02d", c.year!, c.month!) }
    public mutating func note(_ lastFourWeeks: [Album], on date: Date, calendar: Calendar = .current) {
        let top = Array(lastFourWeeks.filter { !$0.isSingle }.prefix(12)); if top.isEmpty { return }
        crates[Self.key(date, calendar: calendar)] = top
        for old in crates.keys.sorted().dropLast(24) { crates[old] = nil }
    }
    /// Newest first, without the month that is still running
    public func earlier(than date: Date, calendar: Calendar = .current) -> [String] { crates.keys.filter { $0 < Self.key(date, calendar: calendar) }.sorted(by: >) }
}
