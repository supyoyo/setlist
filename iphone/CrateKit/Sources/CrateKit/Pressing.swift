import Foundation

/// The random numbers of the web app, so a splatter lands in the same places.
struct Dice {
    private var state: UInt32
    init(_ seed: UInt32) { state = seed == 0 ? 1 : seed }
    mutating func roll() -> Double {
        let mixed = ((state ^ (state >> 15)) &* 2246822519) ^ ((state ^ (state >> 13)) &* 3266489917)
        state = mixed == 0 ? 1 : mixed
        return Double(state) / 4294967296
    }
}

/// How an album's record looks. The same album always gets the same one.
public enum Pressing: String, CaseIterable, Sendable {
    case splatter, marble, split, clear, smoke

    public static func seed(name: String, artist: String) -> UInt32 {
        var h: UInt32 = 2166136261
        for scalar in (name + artist).unicodeScalars { h = (h ^ UInt32(String(scalar).utf16.first!)) &* 16777619 }
        return h
    }
    public init(seed: UInt32) { self = Self.allCases[Int((((seed ^ (seed >> 15)) &* 2246822519) >> 16) % 5)] }

    /// Marble and smoke: two colors folded into each other
    static func swirl(size n: Int, palette: [Lab], smoke: Bool, dice: inout Dice) -> Bitmap {
        let a = palette[0], b = smoke ? Lab(0.16, a.a * 0.2, a.b * 0.2) : palette[1], f = (0 ..< 5).map { _ in dice.roll() * 7 }
        let mix: [RGBA] = (0 ... 64).map { a.mixed(b, Double($0) / 64).rgb }
        let bytes = mix.map { (UInt8(($0.r * 255).rounded()), UInt8(($0.g * 255).rounded()), UInt8(($0.b * 255).rounded())) }
        var out = Bitmap(width: n, height: n); let edge = smoke ? 3.0 : 11.0
        out.pixels.withUnsafeMutableBufferPointer { p in
            for j in 0 ..< n { for i in 0 ..< n {
                let u = Double(i) / Double(n) - 0.5, v = Double(j) / Double(n) - 0.5, q = (u * u + v * v).squareRoot() * 2, t = atan2(v, u)
                let w1 = sin(2 * t + f[0] + q * 8 + 1.5 * sin(3 * t - q * 6 + f[1]))
                let w2 = 0.6 * sin(7 * t + f[2] - q * 11 + 1.4 * sin(2 * t + q * 9 + f[3]))
                let w = w1 + w2 + 0.35 * sin(13 * t + q * 17 + f[4])
                let c = bytes[Int((64 / (1 + exp(-w * edge)) + 0.5).rounded(.down))], o = (j * n + i) * 4
                p[o] = c.0; p[o + 1] = c.1; p[o + 2] = c.2; p[o + 3] = 255
            } }
        }
        return out
    }

    /// Two soft bands of light around the disc, as white with alpha. Drawn as pixels because not every canvas has sweep gradients.
    static func sheen(size n: Int) -> Bitmap {
        let stops: [(Double, Double)] = [(0, 0), (0.05, 0), (0.1, 0.3), (0.16, 0), (0.52, 0), (0.6, 0.22), (0.67, 0), (1, 0)]
        var out = Bitmap(width: n, height: n); let half = Double(n) / 2, reach = half * 0.985
        out.pixels.withUnsafeMutableBufferPointer { p in
            for j in 0 ..< n { for i in 0 ..< n {
                let x = Double(i) + 0.5 - half, y = Double(j) + 0.5 - half, inside = min(1, max(0, reach - (x * x + y * y).squareRoot() + 0.5)); if inside == 0 { continue }
                var at = (atan2(y, x) - 0.35) / (2 * .pi); at -= at.rounded(.down)
                let k = stops.lastIndex { $0.0 <= at } ?? 0, a = stops[k], b = stops[min(k + 1, stops.count - 1)]
                let alpha = b.0 > a.0 ? a.1 + (b.1 - a.1) * (at - a.0) / (b.0 - a.0) : a.1, v = UInt8((alpha * inside * 255).rounded()), o = (j * n + i) * 4
                p[o] = v; p[o + 1] = v; p[o + 2] = v; p[o + 3] = v
            } }
        }
        return out
    }
}
