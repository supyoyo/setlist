import CrateKit
import Foundation

// swift run -c release CrateCheck <fixtures folder> <folder for pictures>
// Draws every wallpaper the web app drew, saves both side by side, and says how far apart they are.
setvbuf(stdout, nil, _IONBF, 0)
let fixtures = CommandLine.arguments[1], out = CommandLine.arguments[2]
let data = try JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: fixtures + "/crate.json"))) as! [String: Any]
var bad = 0
typealias Painter = CratePainter<CairoBrush>
let items: [Painter.Item] = (data["albums"] as! [[String: Any]]).map { a in
    let b = Surface.jpeg(fixtures + "/covers/" + (a["cover"] as! String))!
    // Browsers shrink a cover in slightly different ways, so a close call between two colors can go the other way here.
    // The drawing is judged with the web's colors, and the colors on their own.
    func n(_ v: Any) -> Double { (v as! NSNumber).doubleValue }
    let c = a["color"] as! [String: Any], own = CoverColor(cover: b), accent = (c["accent"] as! [Any]).map(n)
    let web = CoverColor(hue: n(c["hue"]!), light: n(c["light"]!), chroma: n(c["chroma"]!), accent: LCH(accent[0], accent[1], accent[2]), palette: (a["palette_oklab"] as! [[Any]]).map { Lab(n($0[0]), n($0[1]), n($0[2])) })
    func far(_ p: Lab, _ q: Lab) -> Double { let x = p.l - q.l, y = p.a - q.a, z = p.b - q.b; return (x * x + y * y + z * z).squareRoot() }
    let main = far(own.palette[0], web.palette[0]), ground = far(own.ground(.deep).lab, web.ground(.deep).lab), second = far(own.palette[1], web.palette[1])
    if main > 0.03 || ground > 0.01 { bad += 1 }
    print((main > 0.03 || ground > 0.01 ? "FAIL " : "ok   ") + "colors of " + (a["name"] as! String) + String(format: "  main %.3f  background %.3f", main, ground) + (second > 0.05 ? "  (another second color)" : ""))
    return .init(album: Album(id: a["name"] as! String, name: a["name"] as! String, artist: a["artist"] as! String), cover: Surface(b), color: web)
}
/// Mean difference per channel, 0...255, and the share of pixels more than 24 off
func compare(_ a: Surface, _ b: Surface) -> (Double, Double) {
    precondition(a.width == b.width && a.height == b.height); let p = a.bytes, q = b.bytes; var sum = 0, off = 0
    for i in 0 ..< a.width * a.height { var worst = 0; for k in 0 ..< 3 { let d = abs(Int(p[i * 4 + k]) - Int(q[i * 4 + k])); sum += d; worst = max(worst, d) }; if worst > 24 { off += 1 } }
    return (Double(sum) / Double(a.width * a.height * 3), Double(off) / Double(a.width * a.height) * 100)
}
func judge(_ name: String, _ mine: Surface, _ web: Surface, mean: Double, off: Double) {
    let (m, o) = compare(mine, web), fine = m <= mean && o <= off; if !fine { bad += 1 }
    print((fine ? "ok   " : "FAIL ") + name + String(format: "  mean %.2f  off %.2f%%", m, o)); mine.save(out + "/" + name + ".png")
}
for file in try FileManager.default.contentsOfDirectory(atPath: fixtures + "/pictures").sorted() {
    let name = String(file.split(separator: ".")[0]), part = name.split(separator: "-").map(String.init)
    if part[0] == "record" {
        let web = Surface.png(fixtures + "/pictures/" + file)!, big = CairoBrush(Surface(8, 8)), mine = Painter(size: Size(1179, 2556), items: items).record(items[Int(part[1])! - 1], size: 932, on: big)
        let small = Surface(web.width, web.height); CairoBrush(small).draw(mine, in: Box(0, 0, Double(web.width), Double(web.height)), shadow: nil); judge(name, small, web, mean: 5, off: 1.5)
    } else {
        let web = Surface(Surface.jpeg(fixtures + "/pictures/" + file)!), size = Size(Double(web.width), Double(web.height)), mine = Surface(web.width, web.height)
        let p = Painter(size: size, items: items, look: .init(style: part[0] == "vinyl" ? .vinyl : .crate, background: Background(rawValue: part[2])!)), start = Date()
        part[0] == "home" ? p.home(on: CairoBrush(mine)) : p.lock(Int(part[1])! - 1, on: CairoBrush(mine)); print(String(format: "%.1fs ", Date().timeIntervalSince(start)), terminator: ""); judge(name, mine, web, mean: 3, off: 3)
    }
}
print(bad == 0 ? "all pictures match" : "\(bad) pictures differ"); exit(bad == 0 ? 0 : 1)
