#if canImport(CoreGraphics) && canImport(ImageIO)
@testable import CrateKit
import CoreGraphics
import Foundation
import ImageIO
import XCTest

/// Draws with CoreGraphicsBrush and compares with the web app's pictures. Runs on a Mac or in the simulator.
/// The pictures are saved next to each other in a temporary folder, printed at the end. Look at them too.
final class PictureTests: XCTestCase {
    typealias Painter = CratePainter<CoreGraphicsBrush>
    static let pictures = CrateKitTests.fixtures.appendingPathComponent("pictures"), out = FileManager.default.temporaryDirectory.appendingPathComponent("CrateKit")
    func load(_ url: URL) throws -> CGImage { try XCTUnwrap(CGImageSourceCreateWithURL(url as CFURL, nil).flatMap { CGImageSourceCreateImageAtIndex($0, 0, nil) }, url.lastPathComponent) }
    func items() throws -> [Painter.Item] {
        func n(_ v: Any) -> Double { (v as! NSNumber).doubleValue }
        return try (CrateKitTests.json("crate.json")["albums"] as! [[String: Any]]).map { a in
            let c = a["color"] as! [String: Any], accent = (c["accent"] as! [Any]).map(n)
            return .init(album: Album(id: a["name"] as! String, name: a["name"] as! String, artist: a["artist"] as! String), cover: try load(CrateKitTests.fixtures.appendingPathComponent("covers/" + (a["cover"] as! String))),
                         color: CoverColor(hue: n(c["hue"]!), light: n(c["light"]!), chroma: n(c["chroma"]!), accent: LCH(accent[0], accent[1], accent[2]), palette: (a["palette_oklab"] as! [[Any]]).map { Lab(n($0[0]), n($0[1]), n($0[2])) }))
        }
    }
    func judge(_ name: String, _ mine: CGImage, _ web: CGImage, off limit: Double) throws {
        try FileManager.default.createDirectory(at: Self.out, withIntermediateDirectories: true)
        if let d = CGImageDestinationCreateWithURL(Self.out.appendingPathComponent(name + ".png") as CFURL, "public.png" as CFString, 1, nil) { CGImageDestinationAddImage(d, mine, nil); CGImageDestinationFinalize(d) }
        let a = Bitmap(mine), b = Bitmap(web); XCTAssertEqual(a.width, b.width); XCTAssertEqual(a.height, b.height); guard a.pixels.count == b.pixels.count else { return }
        var sum = 0, off = 0
        for i in stride(from: 0, to: a.pixels.count, by: 4) { var worst = 0; for k in 0 ..< 3 { let d = abs(Int(a.pixels[i + k]) - Int(b.pixels[i + k])); sum += d; worst = max(worst, d) }; if worst > 24 { off += 1 } }
        let mean = Double(sum) / Double(a.pixels.count / 4 * 3), share = Double(off) / Double(a.pixels.count / 4) * 100
        print(name, String(format: "mean %.2f off %.2f%%", mean, share)); XCTAssertLessThan(mean, 5, name); XCTAssertLessThan(share, limit, name)
    }
    func testWallpapersMatchTheWebApp() throws {
        let all = try items()
        for file in try FileManager.default.contentsOfDirectory(atPath: Self.pictures.path).sorted() where !file.hasPrefix("record") {
            let name = String(file.split(separator: ".")[0]), part = name.split(separator: "-").map(String.init), web = try load(Self.pictures.appendingPathComponent(file)), brush = CoreGraphicsBrush(width: web.width, height: web.height)
            let p = Painter(size: Size(Double(web.width), Double(web.height)), items: all, look: .init(style: part[0] == "vinyl" ? .vinyl : .crate, background: Background(rawValue: part[2])!))
            if part[0] == "home" { p.home(on: brush) } else { p.lock(Int(part[1])! - 1, on: brush) }
            try judge(name, brush.image, web, off: 3)
        }
        print("Pictures:", Self.out.path)
    }
    func testRecordsMatchTheWebApp() throws {
        let all = try items(), p = Painter(size: Size(1179, 2556), items: all), any = CoreGraphicsBrush(width: 8, height: 8)
        for k in all.indices {
            let web = try load(Self.pictures.appendingPathComponent(String(format: "record-%02d.png", k + 1))), small = CoreGraphicsBrush(width: web.width, height: web.height, opaque: false)
            small.draw(p.record(all[k], size: 932, on: any), in: Box(0, 0, Double(web.width), Double(web.height)), shadow: nil); try judge("record-\(k + 1)", small.image, web, off: 3)
        }
    }
}
#endif
