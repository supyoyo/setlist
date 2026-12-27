#if canImport(CoreGraphics) && canImport(CoreText)
import CoreGraphics
import CoreText
import Foundation

extension RGBA { var cg: CGColor { CGColor(srgbRed: r, green: g, blue: b, alpha: a) } }
extension Box { var cg: CGRect { CGRect(x: x, y: y, width: width, height: height) } }
extension Point { var cg: CGPoint { CGPoint(x: x, y: y) } }
private let sRGB = CGColorSpace(name: CGColorSpace.sRGB)!

extension Bitmap {
    public var image: CGImage {
        CGImage(width: width, height: height, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: width * 4, space: sRGB, bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.premultipliedLast.rawValue), provider: CGDataProvider(data: Data(pixels) as CFData)!, decode: nil, shouldInterpolate: true, intent: .defaultIntent)!
    }
    public init(_ image: CGImage) {
        self.init(width: image.width, height: image.height); let (w, h) = (width, height)
        pixels.withUnsafeMutableBytes { p in
            CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: sRGB, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!.draw(image, in: CGRect(x: 0, y: 0, width: w, height: h))
        }
    }
}

/// The brush on an iPhone. It draws from the top left, in pixels, and may be used off the main thread.
public final class CoreGraphicsBrush: Brush {
    let c: CGContext, height: Double
    /// Names of the fonts on the label. The system font is used if they are missing.
    public static var fonts = (medium: "InstrumentSans-Medium", bold: "InstrumentSans-Bold")

    public init(width: Int, height: Int, opaque: Bool = true) {
        self.height = Double(height)
        c = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0, space: sRGB, bitmapInfo: opaque ? CGImageAlphaInfo.noneSkipLast.rawValue : CGImageAlphaInfo.premultipliedLast.rawValue)!
        c.translateBy(x: 0, y: CGFloat(height)); c.scaleBy(x: 1, y: -1); c.interpolationQuality = .high
    }
    public var image: CGImage { c.makeImage()! }

    private func path(_ s: Shape) -> CGPath {
        let p = CGMutablePath()
        switch s {
        case .box(let b): p.addRect(b.cg)
        case .rounded(let b, let r): p.addRoundedRect(in: b.cg, cornerWidth: min(r, b.width / 2, b.height / 2), cornerHeight: min(r, b.width / 2, b.height / 2))
        case .circle(let m, let r): p.addEllipse(in: CGRect(x: m.x - r, y: m.y - r, width: r * 2, height: r * 2))
        case .ellipse(let b): p.addEllipse(in: b.cg)
        case .polygon(let ps): p.addLines(between: ps.map(\.cg)); p.closeSubpath()
        case .curve(let a, let u, let v, let b): p.move(to: a.cg); p.addCurve(to: b.cg, control1: u.cg, control2: v.cg)
        }
        return p
    }
    /// Shadows ignore the flipped axis, so `down` becomes negative. Core Graphics reads blur as a web canvas does: sigma is half of it.
    private func cast(_ s: Shadow?) { if let s { c.setShadow(offset: CGSize(width: 0, height: -s.down), blur: s.blur, color: s.color.cg) } }

    public func fill(_ shape: Shape, _ paint: Paint, shadow: Shadow?) {
        c.saveGState(); defer { c.restoreGState() }
        func gradient(_ s: [(Double, RGBA)]) -> CGGradient { CGGradient(colorsSpace: sRGB, colors: s.map(\.1.cg) as CFArray, locations: s.map { CGFloat($0.0) })! }
        let all: CGGradientDrawingOptions = [.drawsBeforeStartLocation, .drawsAfterEndLocation]
        if case .color(let color) = paint { cast(shadow); c.addPath(path(shape)); c.setFillColor(color.cg); c.fillPath(); return }
        if shadow != nil { c.saveGState(); cast(shadow); c.addPath(path(shape)); c.setFillColor(CGColor(srgbRed: 0, green: 0, blue: 0, alpha: 1)); c.fillPath(); c.restoreGState() }
        c.addPath(path(shape)); c.clip()
        switch paint {
        case .color: break
        case .linear(let a, let b, let s): c.drawLinearGradient(gradient(s), start: a.cg, end: b.cg, options: all)
        case .radial(let m, let inner, let outer, let squash, let s): c.translateBy(x: m.x, y: m.y); c.scaleBy(x: squash, y: 1); c.drawRadialGradient(gradient(s), startCenter: .zero, startRadius: inner, endCenter: .zero, endRadius: outer, options: all)
        }
    }
    public func stroke(_ shape: Shape, _ color: RGBA, width: Double) { c.addPath(path(shape)); c.setStrokeColor(color.cg); c.setLineWidth(width); c.strokePath() }
    public func draw(_ picture: CGImage, in box: Box, shadow: Shadow?) {
        c.saveGState(); cast(shadow); c.translateBy(x: box.x, y: box.y + box.height); c.scaleBy(x: 1, y: -1); c.draw(picture, in: CGRect(x: 0, y: 0, width: box.width, height: box.height)); c.restoreGState()
    }
    public func draw(_ bitmap: Bitmap, in box: Box) { draw(bitmap.image, in: box, shadow: nil) }
    public func tile(_ bitmap: Bitmap, opacity: Double) { c.saveGState(); c.setAlpha(opacity); c.interpolationQuality = .none; c.draw(bitmap.image, in: CGRect(x: 0, y: 0, width: bitmap.width, height: bitmap.height), byTiling: true); c.restoreGState() }
    public func clipped(to shape: Shape, _ body: () -> Void) { c.saveGState(); c.addPath(path(shape)); c.clip(); body(); c.restoreGState() }
    public func turned(around p: Point, by angle: Double, _ body: () -> Void) { c.saveGState(); c.translateBy(x: p.x, y: p.y); c.rotate(by: angle); body(); c.restoreGState() }

    private func line(_ text: String, _ size: Double, _ weight: Weight, _ color: RGBA) -> CTLine {
        let name = weight == .bold ? Self.fonts.bold : Self.fonts.medium; var font = CTFontCreateWithName(name as CFString, size, nil)
        if CTFontCopyPostScriptName(font) as String != name { font = CTFontCreateUIFontForLanguage(weight == .bold ? .emphasizedSystem : .system, size, nil) ?? font }
        let look: [CFString: Any] = [kCTFontAttributeName: font, kCTForegroundColorAttributeName: color.cg]
        return CTLineCreateWithAttributedString(CFAttributedStringCreate(nil, text as CFString, look as CFDictionary)!)
    }
    public func width(of text: String, size: Double, _ weight: Weight) -> Double { CTLineGetTypographicBounds(line(text, size, weight, .black(1)), nil, nil, nil) }
    public func write(_ text: String, at p: Point, size: Double, _ weight: Weight, _ color: RGBA) {
        let l = line(text, size, weight, color), w = CTLineGetTypographicBounds(l, nil, nil, nil)
        c.saveGState(); c.translateBy(x: p.x - w / 2, y: p.y); c.scaleBy(x: 1, y: -1); c.textMatrix = .identity; c.textPosition = .zero; CTLineDraw(l, c); c.restoreGState()
    }
    public func picture(width: Int, height: Int, _ body: (CoreGraphicsBrush) -> Void) -> CGImage { let b = CoreGraphicsBrush(width: width, height: height, opaque: false); body(b); return b.image }
}
#endif
