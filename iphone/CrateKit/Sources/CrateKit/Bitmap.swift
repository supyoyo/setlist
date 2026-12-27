import Foundation

/// Pixels as RGBA, 8 bits each, alpha already multiplied in, sRGB, top row first.
public struct Bitmap: Equatable, Sendable {
    public let width, height: Int
    public var pixels: [UInt8]

    public init(width: Int, height: Int, pixels: [UInt8]) {
        precondition(width > 0 && height > 0 && pixels.count == width * height * 4)
        (self.width, self.height, self.pixels) = (width, height, pixels)
    }
    public init(width: Int, height: Int) { self.init(width: width, height: height, pixels: [UInt8](repeating: 0, count: width * height * 4)) }

    func eachPixel(_ body: (UInt8, UInt8, UInt8) -> Void) { for i in stride(from: 0, to: pixels.count, by: 4) { body(pixels[i], pixels[i + 1], pixels[i + 2]) } }

    /// A smaller square, each pixel the average of what it covers
    func averaged(_ size: Int) -> Bitmap {
        func weights(_ from: Int) -> [[(Int, Double)]] {
            let step = Double(from) / Double(size)
            return (0 ..< size).map { i in let a = Double(i) * step, b = a + step
                return (Int(a) ..< min(from, Int(b.rounded(.up)))).map { ($0, min(b, Double($0 + 1)) - max(a, Double($0))) }.filter { $0.1 > 0 } }
        }
        let wx = weights(width), wy = weights(height); var out = Bitmap(width: size, height: size)
        pixels.withUnsafeBufferPointer { p in
            for y in 0 ..< size { for x in 0 ..< size {
                var sum = (0.0, 0.0, 0.0, 0.0), all = 0.0
                for (sy, hy) in wy[y] { for (sx, hx) in wx[x] { let i = (sy * width + sx) * 4, w = hx * hy
                    sum.0 += Double(p[i]) * w; sum.1 += Double(p[i + 1]) * w; sum.2 += Double(p[i + 2]) * w; sum.3 += Double(p[i + 3]) * w; all += w } }
                let o = (y * size + x) * 4
                out.pixels[o] = UInt8((sum.0 / all).rounded()); out.pixels[o + 1] = UInt8((sum.1 / all).rounded()); out.pixels[o + 2] = UInt8((sum.2 / all).rounded()); out.pixels[o + 3] = UInt8((sum.3 / all).rounded())
            } }
        }
        return out
    }
}
