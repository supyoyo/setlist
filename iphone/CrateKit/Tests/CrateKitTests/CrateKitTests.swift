@testable import CrateKit
@preconcurrency import Foundation
import XCTest
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif

/// The numbers in iphone/fixtures come from the web app's own code.
final class CrateKitTests: XCTestCase {
    static let fixtures = URL(fileURLWithPath: #filePath).deletingLastPathComponent().appendingPathComponent("../../../fixtures").standardized
    static func json(_ name: String) throws -> [String: Any] { try JSONSerialization.jsonObject(with: Data(contentsOf: fixtures.appendingPathComponent(name))) as! [String: Any] }
    func number(_ v: Any?) -> Double { (v as! NSNumber).doubleValue }
    func close(_ a: Double, _ b: Double, _ by: Double = 0.00001, _ what: String = "", line: UInt = #line) { XCTAssertEqual(a, b, accuracy: by, what, line: line) }
    func album(_ n: Int, single: Bool = false) -> Album { Album(id: "a\(n)", name: "Album \(n)", artist: "Artist", isSingle: single, cover: URL(string: "https://i.scdn.co/image/ab67616d0000b273\(1000 + n)"), link: URL(string: "https://open.spotify.com/album/id\(n)xx")) }

    func testColorsMatchTheWebApp() throws {
        let albums = try Self.json("crate.json")["albums"] as! [[String: Any]], pixels = try Self.json("logic.json")["pixels"] as! [[String: String]]
        for (a, p) in zip(albums, pixels) {
            let name = a["name"] as! String; XCTAssertEqual(a["cover"] as? String, p["cover"])
            func small(_ k: String, _ n: Int) -> Bitmap { Bitmap(width: n, height: n, pixels: [UInt8](Data(base64Encoded: p[k]!)!)) }
            let c = CoverColor(small: small("small_24", 24), medium: small("medium_40", 40)), want = a["color"] as! [String: Any], accent = (want["accent"] as! [Any]).map(number)
            close(c.hue, number(want["hue"]), 0.0001, name); close(c.light, number(want["light"])); close(c.chroma, number(want["chroma"]))
            close(c.accent.l, accent[0]); close(c.accent.c, accent[1]); close(c.accent.h, accent[2], 0.0001)
            let pal = (a["palette_oklab"] as! [[Any]]).map { $0.map(number) }; XCTAssertEqual(c.palette.count, pal.count, name)
            for (x, y) in zip(c.palette, pal) { close(x.l, y[0], 0.00001, name); close(x.a, y[1]); close(x.b, y[2]) }
            for (key, value) in a["ground_oklch"] as! [String: [Any]] { let g = c.ground(Background(rawValue: key)!), v = value.map(number); close(g.l, v[0], 0.00001, name + key); close(g.c, v[1], 0.00001, name + key); if v[1] > 0 { close(g.h, v[2], 0.0001, name + key) } }
        }
    }
    func testEveryAlbumGetsTheSameRecordAsOnTheWeb() throws {
        for a in try Self.json("crate.json")["albums"] as! [[String: Any]] {
            let seed = Pressing.seed(name: a["name"] as! String, artist: a["artist"] as! String)
            XCTAssertEqual(seed, (a["seed"] as! NSNumber).uint32Value); XCTAssertEqual(Pressing(seed: seed).rawValue, a["pressing"] as? String)
        }
    }
    func testLayoutsMatchOnEveryScreen() throws {
        for (key, value) in try Self.json("crate.json")["geometry_pixels"] as! [String: [String: Any]] {
            let s = key.split(separator: "x").map { Double($0)! }, size = Size(s[0], s[1])
            for style in [Style.crate, .vinyl] {
                let want = value[style.rawValue] as! [String: Any], disc = want["disc"] as! [String: Any], t = Layout.lock(style, size)
                close(t.x, number(want["x"]), 0.001, key); close(t.y, number(want["y"]), 0.001, key); close(t.side, number(want["s"]), 0.001, key)
                close(t.disc!.x, number(disc["x"]), 0.001, key); close(t.disc!.y, number(disc["y"]), 0.001, key); close(t.disc!.r, number(disc["r"]), 0.001, key)
            }
            for (n, tiles) in value["collage"] as! [String: [[Any]]] {
                let got = Layout.collage(Int(n)!, size); XCTAssertEqual(got.count, tiles.count)
                for (t, w) in zip(got, tiles) { close(t.x, number(w[0]), 0.001, key + " " + n); close(t.y, number(w[1]), 0.001, key + " " + n); close(t.side, number(w[2]), 0.001, key + " " + n) }
            }
        }
    }
    func testEveryCollageStaysOnScreenAndNothingOverlaps() {
        for (w, h) in [(1320.0, 2868.0), (1179, 2556), (750, 1334)] { for n in 1 ... 24 {
            let tiles = Layout.collage(n, Size(w, h)); XCTAssertEqual(tiles.count, n)
            for (i, a) in tiles.enumerated() {        // a third of a pixel over is as on the web; the painter snaps it to the edge
                XCTAssert(a.x > -0.5 && a.y > -0.5 && a.x + a.side < w + 0.5 && a.y + a.side < h + 0.5, "\(n) on \(w)")
                for b in tiles[(i + 1)...] { XCTAssert(a.x + a.side <= b.x + 0.01 || b.x + b.side <= a.x + 0.01 || a.y + a.side <= b.y + 0.01 || b.y + b.side <= a.y + 0.01, "\(n) on \(w)") }
            }
        } }
    }
    func testRankingMatchesTheWebApp() throws {
        let j = try Self.json("logic.json"), data = try JSONSerialization.data(withJSONObject: ["items": j["tracks"]!, "next": NSNull()])
        let got = Spotify.rank(try JSONDecoder().decode(Spotify.Page.self, from: data).items.map(\.value)), want = j["ranked"] as! [[String: Any]]
        XCTAssertEqual(got.map(\.id), want.map { $0["id"] as! String }); XCTAssertEqual(got.map(\.name), want.map { $0["name"] as! String }); XCTAssertEqual(got.map(\.artist), want.map { $0["artist"] as! String })
        XCTAssertEqual(got.map { $0.cover?.absoluteString }, want.map { $0["cover"] as? String }); XCTAssertEqual(got.map(\.isSingle), want.map { $0["type"] as? String == "single" })
    }

    // MARK: Which albums

    func testForgottenAlbumsAreSpreadAndNeverRepeat() {
        let top = (0 ..< 30).map { album($0) }, year = [album(50), album(51, single: true), album(2), album(52), album(53)] + (100 ..< 130).map { album($0) }
        let l = Listening(chosen: top, month: top, halfYear: [], year: year)
        XCTAssertEqual(l.forgotten.prefix(3).map(\.id), ["a50", "a52", "a53"])
        let c = Crate.top(l, .twelve); XCTAssertEqual(c.albums.count, 12); XCTAssertEqual(Set(c.albums.map(\.id)).count, 12)
        XCTAssertEqual(c.forgotten, ["a50", "a52", "a53"]); XCTAssertEqual(c.albums[3].id, "a50"); XCTAssertEqual(c.albums[6].id, "a52"); XCTAssertEqual(c.albums[9].id, "a53")
        XCTAssertEqual(Crate.top(l, .six).forgotten.count, 1); XCTAssertEqual(Crate.top(l, .twentyFour).forgotten.count, 5)
        XCTAssertEqual(Crate.top(l, .twelve, withForgotten: false).albums, Array(top.prefix(12)))
        XCTAssertEqual(Crate.top(Listening(chosen: Array(top.prefix(3)), month: [], halfYear: [], year: []), .twelve).albums.count, 3)
        XCTAssertEqual(Crate.top(Listening(chosen: [], month: [], halfYear: [], year: []), .six).albums, [])
    }
    func testThemes() {
        func c(_ hue: Double, _ light: Double) -> CoverColor { CoverColor(hue: hue, light: light, chroma: 0.1, accent: LCH(0.5, 0.1, hue), palette: []) }
        let l = Listening(chosen: [album(1), album(2), album(3)], month: [], halfYear: [], year: [album(4), album(1)]), colors = ["a1": c(235, 0.9), "a2": c(45, 0.5), "a3": c(140, 0.1), "a4": c(230, 0.4)]
        XCTAssertEqual(Crate.themed(.dark, l, .six, colors: colors).albums.map(\.id), ["a3", "a4", "a2", "a1"])
        XCTAssertEqual(Crate.themed(.warm, l, .six, colors: colors).albums.first?.id, "a2"); XCTAssertEqual(Crate.themed(.cool, l, .six, colors: colors).albums.first?.id, "a1")
    }
    func testMonthsKeepTwoYears() {
        var m = Months(), utc = Calendar(identifier: .gregorian); utc.timeZone = TimeZone(identifier: "UTC")!
        func day(_ month: Int) -> Date { utc.date(from: DateComponents(year: 2026, month: 1 + month, day: 27))! }
        for k in 0 ..< 30 { m.note([album(k), album(99, single: true)], on: day(k), calendar: utc) }
        XCTAssertEqual(m.crates.count, 24); XCTAssertEqual(m.earlier(than: day(29), calendar: utc).first, "2028-05"); XCTAssertEqual(m.earlier(than: day(29), calendar: utc).count, 23); XCTAssertEqual(m.crates["2028-06"]?.map(\.id), ["a29"])
        m.note([], on: day(29), calendar: utc); XCTAssertEqual(m.crates["2028-06"]?.count, 1)
    }
    func testBadge() { let c = Crate(albums: [album(1), album(2), album(3)]); XCTAssertEqual(c.fresh(since: ["a1", "a9", "a8"]), 2); XCTAssertEqual(c.fresh(since: ["a1"]), 0) }

    // MARK: Links

    func testLinksWorkBothWays() throws {
        let d = try Self.json("crate.json"), web = d["link_text"] as! String, want = d["albums"] as! [[String: Any]]
        if !web.isEmpty { let got = try XCTUnwrap(CrateLink.albums(from: web)); XCTAssertEqual(got.map(\.name), want.map { $0["name"] as! String }); XCTAssertEqual(got.map(\.artist), want.map { $0["artist"] as! String }) }
        let mine = [album(1), Album(id: "x", name: "Ænima 夜 \"quoted\" / 👩‍🎤", artist: "Sigur Rós", cover: URL(string: "https://i.scdn.co/image/abcd1234"), link: URL(string: "https://open.spotify.com/album/4aawyAB9vmqN3uQ7FjRGTy"))]
        let text = CrateLink.text(for: mine), back = try XCTUnwrap(CrateLink.albums(inMessage: "Look at my crate https://supyoyo.github.io/setlist/#crate=\(text) yes"))
        XCTAssertEqual(back.map(\.name), mine.map(\.name)); XCTAssertEqual(back.map(\.cover), mine.map(\.cover)); XCTAssertEqual(back.map(\.link), mine.map(\.link))
    }
    func testHostileLinksAreRefused() {
        func pack(_ s: String) -> String { SpotifySignIn.web64(Data(s.utf8)) }
        for bad in ["", "%%%", pack("{}"), pack("[]"), pack("[1,null,[2]]"), pack(#"[["../evil","-abcd","n","a"]]"#), pack(#"[["good1","x/../../y","n","a"]]"#), pack(#"[["good1","-abcd","","a"]]"#), String(repeating: "A", count: 9004)] { XCTAssertNil(CrateLink.albums(from: bad), bad) }
        XCTAssertEqual(CrateLink.albums(from: pack("[" + Array(repeating: #"["good1","-abcd","n","a"]"#, count: 60).joined(separator: ",") + "]"))?.count, 24)
        XCTAssertNil(CrateLink.albums(inMessage: "nothing here"))
    }

    // MARK: Spotify

    actor Server { var asked: [String] = [], replies: [(String, Int, String)]; init(_ r: [(String, Int, String)]) { replies = r }
        func answer(_ r: URLRequest) throws -> (Data, Int) {
            let url = r.url!.absoluteString; asked.append(url + " " + (r.value(forHTTPHeaderField: "Authorization") ?? "") + (r.httpBody.map { String(decoding: $0, as: UTF8.self) } ?? ""))
            guard let i = replies.firstIndex(where: { url.contains($0.0) }) else { throw URLError(.notConnectedToInternet) }; let x = replies.remove(at: i); return (Data(x.2.utf8), x.1) } }
    final class Box: @unchecked Sendable { var token: SpotifyToken?; init(_ t: SpotifyToken?) { token = t } }
    func page(_ names: [String], next: String? = nil) -> String { "{\"items\":[" + names.map { "{\"album\":{\"name\":\"\($0)\",\"album_type\":\"album\",\"images\":[{\"url\":\"https://i.scdn.co/image/abcd\"}],\"artists\":[{\"id\":\"z\",\"name\":\"Z\"}]}}" }.joined(separator: ",") + "],\"next\":" + (next.map { "\"\($0)\"" } ?? "null") + "}" }
    func make(_ replies: [(String, Int, String)], expired: Bool = false) -> (Spotify, Server, Box) {
        let t = SpotifyToken(access: "A1", refresh: "R1", until: Date().addingTimeInterval(expired ? -5 : 900)), s = Server(replies), b = Box(t)
        return (Spotify(clientID: "cid", token: t, save: { b.token = $0 }, fetch: { try await s.answer($0) }), s, b)
    }
    func problem(_ s: Spotify, line: UInt = #line) async -> SpotifyProblem? { do { _ = try await s.albums(.month); XCTFail("should fail", line: line); return nil } catch { return error as? SpotifyProblem } }

    func testPagesAndForeignNextLinks() async throws {
        var (s, server, _) = make([("top/tracks", 200, page(["One"], next: "https://api.spotify.com/v1/more")), ("v1/more", 200, page(["Two"], next: "https://evil.example/x"))])
        var got = try await s.albums(.year); XCTAssertEqual(got.map(\.name), ["One", "Two"]); var n = await server.asked.count; XCTAssertEqual(n, 2)
        (s, server, _) = make([("top/tracks", 200, page(["One"], next: "https://api.spotify.com/v1/more")), ("v1/more", 500, "")])
        got = try await s.albums(.year); XCTAssertEqual(got.map(\.name), ["One"]); n = await server.asked.count; XCTAssertEqual(n, 2)
    }
    func testRenewsOnceForRequestsAtTheSameTime() async throws {
        let (s, server, box) = make([("api/token", 200, #"{"access_token":"A2","expires_in":3600}"#), ("top/tracks", 200, page(["One"])), ("top/tracks", 200, page(["One"])), ("top/tracks", 200, page(["One"]))], expired: true)
        async let a = s.albums(.month), b = s.albums(.halfYear), c = s.albums(.year); _ = try await (a, b, c)
        let asked = await server.asked; XCTAssertEqual(asked.filter { $0.contains("api/token") }.count, 1); XCTAssertEqual(asked.filter { $0.contains("Bearer A2") }.count, 3)
        XCTAssertEqual(box.token?.access, "A2"); XCTAssertEqual(box.token?.refresh, "R1")
    }
    func testRejectedTokenIsRenewedOnce() async throws {
        var (s, _, box) = make([("top/tracks", 401, ""), ("api/token", 200, #"{"access_token":"A2","refresh_token":"R2","expires_in":3600}"#), ("top/tracks", 200, page(["One"]))])
        let got = try await s.albums(.month); XCTAssertEqual(got.count, 1); XCTAssertEqual(box.token?.refresh, "R2")
        (s, _, box) = make([("top/tracks", 401, ""), ("api/token", 200, #"{"access_token":"A2","expires_in":3600}"#), ("top/tracks", 401, "")])
        var p = await problem(s); XCTAssertEqual(p, .expired); XCTAssertNil(box.token)
        (s, _, box) = make([("api/token", 400, #"{"error":"invalid_grant"}"#)], expired: true); p = await problem(s); XCTAssertEqual(p, .expired); XCTAssertNil(box.token)
    }
    func testBeingOfflineKeepsYouSignedIn() async {
        for replies in [[], [("api/token", 503, "oops")]] as [[(String, Int, String)]] { let (s, _, box) = make(replies, expired: true), p = await problem(s); XCTAssertEqual(p?.kind, .network); XCTAssertNotNil(box.token) }
        for (status, body, want) in [(403, "Active premium subscription required", SpotifyProblem.premium), (403, "", .guestList), (429, "", .busy), (500, "", .broken), (200, "not json", .broken)] { let (s, _, box) = make([("top/tracks", status, body)]), p = await problem(s); XCTAssertEqual(p, want); XCTAssertNotNil(box.token) }
    }
    func testSignIn() async throws {
        let s = SpotifySignIn(clientID: "cid", redirect: "setlist://done", verifier: "v", state: "st") { _ in Data([0xFB, 0xFF]) }
        XCTAssertEqual(s.challenge, "-_8"); XCTAssert(s.page.absoluteString.contains("scope=user-top-read")); XCTAssertEqual(try s.code(from: URL(string: "setlist://done?code=C&state=st")!), "C")
        for bad in ["setlist://done?code=C&state=other", "setlist://done", "setlist://done?error=access_denied&state=st"] { XCTAssertThrowsError(try s.code(from: URL(string: bad)!)) }
        let (api, server, box) = make([("api/token", 200, #"{"access_token":"A9","refresh_token":"R9","expires_in":3600}"#)]); try await api.finish(s, with: URL(string: "setlist://done?code=C%2B1&state=st")!)
        XCTAssertEqual(box.token?.refresh, "R9"); let asked = await server.asked; XCTAssert(asked[0].contains("code=C%2B1") && asked[0].contains("code_verifier=v") && asked[0].contains("redirect_uri=setlist%3A%2F%2Fdone"))
        #if canImport(CryptoKit)
        let real = SpotifySignIn(clientID: "cid", redirect: "x://y"); XCTAssertEqual(real.verifier.count, 64); XCTAssertEqual(real.challenge.count, 43)
        #endif
    }
}
