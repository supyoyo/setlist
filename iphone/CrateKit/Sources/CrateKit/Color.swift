import Foundation

/// OKLCH: lightness 0...1, chroma, hue in degrees. The same numbers as `ground`, `inks` and `oklch` in web/index.src.html.
public struct LCH: Equatable, Sendable {
    public var l, c, h: Double
    public init(_ l: Double, _ c: Double, _ h: Double) { (self.l, self.c, self.h) = (l, c, h) }
    public var lab: Lab { Lab(l, c * cos(h * .pi / 180), c * sin(h * .pi / 180)) }
}

public struct Lab: Equatable, Sendable {
    public var l, a, b: Double
    public init(_ l: Double, _ a: Double, _ b: Double) { (self.l, self.a, self.b) = (l, a, b) }

    /// sRGB, 0...1, clipped
    public var rgb: RGBA {
        let l1 = l + 0.3963377774 * a + 0.2158037573 * b, m1 = l - 0.1055613458 * a - 0.0638541728 * b, s1 = l - 0.0894841775 * a - 1.2914855480 * b
        let lc = l1 * l1 * l1, mc = m1 * m1 * m1, sc = s1 * s1 * s1
        func out(_ v: Double) -> Double { min(1, max(0, v <= 0.0031308 ? 12.92 * v : 1.055 * pow(v, 1 / 2.4) - 0.055)) }
        return RGBA(out(4.0767416621 * lc - 3.3077115913 * mc + 0.2309699292 * sc),
                    out(-1.2684380046 * lc + 2.6097574011 * mc - 0.3413193965 * sc),
                    out(-0.0041960863 * lc - 0.7034186147 * mc + 1.7076147010 * sc))
    }

    func mixed(_ o: Lab, _ t: Double) -> Lab { Lab(l + (o.l - l) * t, a + (o.a - a) * t, b + (o.b - b) * t) }
}

public struct RGBA: Equatable, Sendable {
    public var r, g, b, a: Double
    public init(_ r: Double, _ g: Double, _ b: Double, _ a: Double = 1) { (self.r, self.g, self.b, self.a) = (r, g, b, a) }
    static func white(_ a: Double) -> RGBA { RGBA(1, 1, 1, a) }
    static func black(_ a: Double) -> RGBA { RGBA(0, 0, 0, a) }
    static func bytes(_ r: Double, _ g: Double, _ b: Double, _ a: Double = 1) -> RGBA { RGBA(r / 255, g / 255, b / 255, a) }
    public func opacity(_ a: Double) -> RGBA { RGBA(r, g, b, a) }
}

private let linear: [Double] = (0 ..< 256).map { let v = Double($0) / 255; return v <= 0.04045 ? v / 12.92 : pow((v + 0.055) / 1.055, 2.4) }

func oklch(_ r: UInt8, _ g: UInt8, _ b: UInt8) -> LCH {
    let r = linear[Int(r)], g = linear[Int(g)], b = linear[Int(b)]
    let l = cbrt(0.4122 * r + 0.5363 * g + 0.0515 * b), m = cbrt(0.2119 * r + 0.6807 * g + 0.1074 * b), s = cbrt(0.0883 * r + 0.2817 * g + 0.63 * b)
    let L = 0.2105 * l + 0.7936 * m - 0.0041 * s, A = 1.978 * l - 2.4286 * m + 0.4506 * s, B = 0.0259 * l + 0.7828 * m - 0.8087 * s
    return LCH(L, (A * A + B * B).squareRoot(), (atan2(B, A) * 180 / .pi + 360).truncatingRemainder(dividingBy: 360))
}

/// What the app needs to know about a cover's colors. Work it out once per cover and keep it; the cover itself is never changed.
public struct CoverColor: Equatable, Sendable {
    public var hue, light, chroma: Double
    public var accent: LCH
    public var palette: [Lab]

    public init(hue: Double, light: Double, chroma: Double, accent: LCH, palette: [Lab]) {
        (self.hue, self.light, self.chroma, self.accent, self.palette) = (hue, light, chroma, accent, palette)
    }

    /// Any square picture. It is averaged down to the two small sizes the colors are read from.
    public init(cover: Bitmap) { self.init(small: cover.averaged(24), medium: cover.averaged(40)) }

    /// `small` is 24 by 24, `medium` 40 by 40
    public init(small: Bitmap, medium: Bitmap) {
        var bins = [[Double]](repeating: [0, 0, 0, 0, 0], count: 18), light = 0.0, chroma = 0.0
        let count = Double(small.width * small.height)
        small.eachPixel { r, g, b in
            let p = oklch(r, g, b), turn = p.h * .pi / 180, w = p.c * p.c, i = min(17, Int(p.h / 20))
            light += p.l; chroma += p.c
            bins[i][0] += w; bins[i][1] += w * sin(turn); bins[i][2] += w * cos(turn); bins[i][3] += w * p.l; bins[i][4] += w * p.c
        }
        // Each hue is judged together with its two neighbors, so a color on the line between two bins is not split.
        var near = bins
        for i in 0 ..< 18 { let left = bins[(i + 17) % 18], right = bins[(i + 1) % 18]; for k in 0 ..< 5 { near[i][k] += 0.6 * (left[k] + right[k]) } }
        var top = near[0]; for b in near where b[0] > top[0] { top = b }
        light /= count; chroma /= count
        let hue = (atan2(top[1], top[2]) * 180 / .pi + 360).truncatingRemainder(dividingBy: 360), sum = top[0] == 0 ? 1 : top[0], real = top[0] > 0.025 * count / 576
        self.init(hue: hue, light: light, chroma: chroma, accent: LCH(real ? top[3] / sum : light, real ? min(0.19, top[4] / sum) : 0, hue), palette: Self.palette(medium, light: light))
    }

    /// Two to four colors that cover the most ground, kept well apart. Always at least three.
    static func palette(_ picture: Bitmap, light: Double) -> [Lab] {
        struct Bin { var n = 0.0, l = 0.0, a = 0.0, b = 0.0
            var worth: Double { n * (0.25 + (a * a + b * b).squareRoot() / n * 9) }
            var mean: Lab { Lab(l / n, a / n, b / n) } }
        struct Key: Hashable { let l, a, b: Int }
        var place: [Key: Int] = [:], bins: [Bin] = []
        func half(_ v: Double) -> Int { Int((v + 0.5).rounded(.down)) }            // rounds as JavaScript does
        picture.eachPixel { r, g, b in
            let p = oklch(r, g, b).lab, key = Key(l: Int(p.l * 7), a: half(p.a * 16), b: half(p.b * 16)), i = place[key] ?? { bins.append(Bin()); place[key] = bins.count - 1; return bins.count - 1 }()
            bins[i].n += 1; bins[i].l += p.l; bins[i].a += p.a; bins[i].b += p.b
        }
        func far(_ p: Lab, _ q: Lab) -> Double { let x = (p.l - q.l) * 0.9, y = (p.a - q.a) * 2.2, z = (p.b - q.b) * 2.2; return (x * x + y * y + z * z).squareRoot() }
        var out: [Lab] = []
        for bin in bins.filter({ $0.n > 9 }).stableSorted(by: { $0.worth > $1.worth }) {
            let p = bin.mean; if out.allSatisfy({ far(p, $0) > 0.2 }) { out.append(p) }
            if out.count == 4 { break }
        }
        if out.isEmpty { out.append(Lab(light, 0, 0)) }
        while out.count < 3 { let p = out[0], third = out.count == 2; out.append(Lab(p.l > 0.55 ? (third ? 0.42 : 0.25) : (third ? 0.68 : 0.85), p.a * 0.4, p.b * 0.4)) }
        return out
    }
}

public enum Background: String, CaseIterable, Codable, Sendable {
    case deep, rich, light, paper, black, white
    /// Only these change with the album.
    public var followsAlbum: Bool { self == .deep || self == .rich || self == .light }
}

/// From this lightness up, dark text reads better than white.
let pale = 0.56

/// What each hue can carry, tuned by eye: cover hue, hue used, then lightness and chroma for deep, rich and light.
private let inks: [[Double]] = [
    [0, 358, 0.255, 0.075, 0.46, 0.125, 0.895, 0.038], [27, 24, 0.255, 0.078, 0.46, 0.145, 0.89, 0.036], [55, 46, 0.26, 0.055, 0.5, 0.115, 0.9, 0.042],
    [80, 66, 0.265, 0.034, 0.52, 0.085, 0.915, 0.048], [105, 92, 0.265, 0.026, 0.5, 0.07, 0.925, 0.052], [130, 134, 0.265, 0.036, 0.46, 0.075, 0.915, 0.044],
    [150, 155, 0.26, 0.045, 0.44, 0.082, 0.905, 0.038], [195, 200, 0.26, 0.043, 0.44, 0.072, 0.905, 0.032], [235, 242, 0.255, 0.055, 0.45, 0.09, 0.9, 0.034],
    [264, 264, 0.25, 0.078, 0.44, 0.135, 0.89, 0.036], [300, 300, 0.25, 0.076, 0.43, 0.13, 0.89, 0.036], [360, 358, 0.255, 0.075, 0.46, 0.125, 0.895, 0.038]]

extension CoverColor {
    public func ground(_ background: Background) -> LCH {
        let k = pow(min(1, max(0, chroma - 0.008) / 0.075), 0.8), full = min(1, accent.c / 0.13), h = (hue + 360).truncatingRemainder(dividingBy: 360)
        let i = max(1, inks.firstIndex { $0[0] >= h } ?? inks.count - 1), a = inks[i - 1], b = inks[i], u = (h - a[0]) / (b[0] - a[0]), turn = i == 1 ? 26 : b[1] - a[1]
        let v = (0 ..< 8).map { a[$0] + (b[$0] - a[$0]) * u }, used = (a[1] + turn * u + 360).truncatingRemainder(dividingBy: 360)
        switch background {
        case .deep: return LCH(v[2] + 0.015, v[3] * k, used)
        case .rich: return LCH(v[4] - 0.04 * (1 - k), v[5] * k * full, used)
        case .light: return LCH(v[6] + 0.02 * (1 - k), v[7] * k, h)
        case .paper: return LCH(0.955, 0.013, 85)
        case .black: return LCH(0, 0, 0)
        case .white: return LCH(1, 0, 0)
        }
    }
}

extension Sequence {
    /// Equal items keep their order, which Swift's own sort does not promise.
    func stableSorted(by earlier: (Element, Element) -> Bool) -> [Element] {
        enumerated().sorted { earlier($0.element, $1.element) || (!earlier($1.element, $0.element) && $0.offset < $1.offset) }.map(\.element)
    }
}
