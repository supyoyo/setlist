import Foundation

public struct Size: Equatable, Sendable { public var width, height: Double; public init(_ width: Double, _ height: Double) { (self.width, self.height) = (width, height) } }

/// A whole, square cover, and where its record is
public struct Tile: Equatable, Sendable {
    public struct Disc: Equatable, Sendable { public var x, y, r: Double }
    public var x, y, side: Double
    /// Rounded corners and a shadow. Without it the cover runs edge to edge.
    public var framed = false
    public var disc: Disc?
}

public enum Style: String, Codable, Sendable { case crate, vinyl }

/// Positions in pixels, from the top left. Nothing on a Lock Screen goes above 27.5% of the height.
public enum Layout {
    public static func lock(_ style: Style, _ size: Size) -> Tile {
        let W = size.width, H = size.height, top = H * 0.275, low = H * 0.875, safe = low - top
        switch style {
        case .crate:
            let u = W / 393, open = H - 142 * u - top, s = min(290 * u, (open - 32 * u) * 0.655), v = s / 290, zone = min(152 * u, open - s - 32 * u)
            let x = (W - 345 * v) / 2, y = top + max(0, (open - s - 32 * u - zone) / 2)
            return Tile(x: x, y: y, side: s, framed: true, disc: .init(x: x + 207 * v, y: y + s / 2, r: 138 * v))
        case .vinyl:
            let k = min(W, safe / 1.295), s = 0.8092 * k, y = max(top, min(H * 0.277, low - 1.295 * k)), x = (W - s) / 2
            return Tile(x: x, y: y, side: s, framed: true, disc: .init(x: W / 2, y: y + 0.9008 * k, r: 0.3944 * k))
        }
    }

    /// The Home Screen collage: every cover once, in rows of growing number, edge to edge. The rows that fit the screen best win.
    public static func collage(_ count: Int, _ size: Size) -> [Tile] {
        guard count > 0 else { return [] }
        let W = size.width, R = size.height / W, tall: ([Int]) -> Double = { $0.reduce(0) { $0 + 1 / Double($1) } }
        func done(_ list: [(Double, Double, Double, Bool)]) -> [Tile] { list.map { Tile(x: $0.0 * W, y: $0.1 * W, side: $0.2 * W, framed: $0.3) } }
        if count < 5 {                 // a column, each smaller than the last
            let q = [0, 1, 0.8, 0.74, 0.76][count], sides = (0 ..< count).map { pow(q, Double($0)) }, all = sides.reduce(0, +), s = min(1, R * 0.94 / all), gap = (R - s * all) / Double(count + 1); var y = gap
            return done(sides.map { let side = s * $0; defer { y += side + gap }; return ((1 - side) / 2, y, side, false) })
        }
        var best: [Int] = [], score = -9.0
        func add(_ rows: [Int], _ left: Int) {
            if left == 0 { let t = tall(rows), v = min(t / R, R / t) - (rows.count > 1 && rows[1] == 1 ? 0.15 : 0) - (rows[0] > 1 ? 0.1 : 0); if v > score { score = v; best = rows }; return }
            let from = rows.last ?? 1; if from > min(6, left) { return }
            for k in from ... min(6, left) where left == k || left >= 2 * k { add(rows + [k], left - k) }
        }
        add([], count)
        let t = tall(best), spare = R - t, rows = Double(best.count); var gap = 0.0, margin = 0.0, y = 0.0
        if spare < 0.004 { margin = (1 - R / t) / 2; if margin > 0.001 && margin < 0.03 { margin = (t - R) / (2 * (t - 1)); y = margin } }
        else { let even = spare / (t - 1); gap = t > 1 && even < 0.05 && even >= 0.004 ? even : 0; y = gap > 0 ? 0 : spare < 0.2 ? spare : spare / 2 }
        _ = rows; var out: [(Double, Double, Double, Bool)] = []
        for k in best { let s = (1 - 2 * margin - Double(k - 1) * gap) / Double(k); for i in 0 ..< k { out.append((margin + Double(i) * (s + gap), y, s, false)) }; y += s + gap }
        return done(out)
    }
}
