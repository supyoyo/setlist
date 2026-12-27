import CCairo
import CrateKit
import Foundation

/// A cairo picture, kept alive by its owner
final class Surface {
    let raw: OpaquePointer, width, height: Int
    init(_ w: Int, _ h: Int) { raw = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, Int32(w), Int32(h)); (width, height) = (w, h) }
    deinit { cairo_surface_destroy(raw) }
    convenience init(_ b: Bitmap) {
        self.init(b.width, b.height); let p = cairo_image_surface_get_data(raw)!, stride = Int(cairo_image_surface_get_stride(raw))
        for y in 0 ..< b.height { for x in 0 ..< b.width { let i = (y * b.width + x) * 4, o = y * stride + x * 4; p[o] = b.pixels[i + 2]; p[o + 1] = b.pixels[i + 1]; p[o + 2] = b.pixels[i]; p[o + 3] = b.pixels[i + 3] } }
        cairo_surface_mark_dirty(raw)
    }
    static func png(_ path: String) -> Surface? {
        guard let r = cairo_image_surface_create_from_png(path), cairo_surface_status(r) == CAIRO_STATUS_SUCCESS else { return nil }
        let s = Surface(Int(cairo_image_surface_get_width(r)), Int(cairo_image_surface_get_height(r))), c = cairo_create(s.raw); cairo_set_source_surface(c, r, 0, 0); cairo_paint(c); cairo_destroy(c); cairo_surface_destroy(r); return s
    }
    static func jpeg(_ path: String) -> Bitmap? {
        var w: Int32 = 0, h: Int32 = 0; guard let p = read_jpeg(path, &w, &h) else { return nil }; defer { free(p) }
        return Bitmap(width: Int(w), height: Int(h), pixels: Array(UnsafeBufferPointer(start: p, count: Int(w * h) * 4)))
    }
    var bytes: UnsafeMutablePointer<UInt8> { cairo_surface_flush(raw); return cairo_image_surface_get_data(raw)! }
    func save(_ path: String) { cairo_surface_write_to_png(raw, path) }
}

final class CairoBrush: Brush {
    let surface: Surface, c: OpaquePointer
    init(_ s: Surface) { surface = s; c = cairo_create(s.raw) }
    deinit { cairo_destroy(c) }

    private func path(_ s: Shape) {
        cairo_new_path(c)
        switch s {
        case .box(let b): cairo_rectangle(c, b.x, b.y, b.width, b.height)
        case .rounded(let b, let r):
            cairo_arc(c, b.x + b.width - r, b.y + r, r, -.pi / 2, 0); cairo_arc(c, b.x + b.width - r, b.y + b.height - r, r, 0, .pi / 2)
            cairo_arc(c, b.x + r, b.y + b.height - r, r, .pi / 2, .pi); cairo_arc(c, b.x + r, b.y + r, r, .pi, .pi * 1.5); cairo_close_path(c)
        case .circle(let p, let r): cairo_arc(c, p.x, p.y, r, 0, .pi * 2)
        case .ellipse(let b): cairo_save(c); cairo_translate(c, b.x + b.width / 2, b.y + b.height / 2); cairo_scale(c, b.width / 2, b.height / 2); cairo_arc(c, 0, 0, 1, 0, .pi * 2); cairo_restore(c)
        case .polygon(let ps): for (i, p) in ps.enumerated() { i == 0 ? cairo_move_to(c, p.x, p.y) : cairo_line_to(c, p.x, p.y) }; cairo_close_path(c)
        case .curve(let a, let p, let q, let b): cairo_move_to(c, a.x, a.y); cairo_curve_to(c, p.x, p.y, q.x, q.y, b.x, b.y)
        }
    }
    private func source(_ p: Paint) {
        func stops(_ g: OpaquePointer, _ list: [(Double, RGBA)]) { for (t, k) in list { cairo_pattern_add_color_stop_rgba(g, t, k.r, k.g, k.b, k.a) }; cairo_set_source(c, g); cairo_pattern_destroy(g) }
        switch p {
        case .color(let k): cairo_set_source_rgba(c, k.r, k.g, k.b, k.a)
        case .linear(let a, let b, let s): stops(cairo_pattern_create_linear(a.x, a.y, b.x, b.y), s)
        case .radial(let m, let i, let o, let q, let s):
            let g = cairo_pattern_create_radial(0, 0, i, 0, 0, o)!; var t = cairo_matrix_t(); cairo_matrix_init_scale(&t, 1 / q, 1); cairo_matrix_translate(&t, -m.x, -m.y); cairo_pattern_set_matrix(g, &t); stops(g, s)
        }
    }
    /// The shadow of whatever `body` draws, blurred as a web canvas does it
    private func cast(_ s: Shadow?, _ body: (CairoBrush) -> Void) {
        guard let s else { return }
        let w = surface.width, h = surface.height, shape = Surface(w, h); body(CairoBrush(shape))
        let p = shape.bytes; var a = [Float](repeating: 0, count: w * h); for i in 0 ..< w * h { a[i] = Float(p[i * 4 + 3]) }
        let sigma = s.blur / 2, r = max(1, Int(sigma * 3)), k = (-r ... r).map { Float(exp(-Double($0 * $0) / (2 * sigma * sigma))) }, sum = k.reduce(0, +), kernel = k.map { $0 / sum }
        func pass(_ src: [Float], _ n: Int, _ m: Int) -> [Float] {        // blurs along rows and turns the picture
            var out = [Float](repeating: 0, count: n * m)
            src.withUnsafeBufferPointer { q in kernel.withUnsafeBufferPointer { g in out.withUnsafeMutableBufferPointer { o in
                for y in 0 ..< m { let row = y * n; var line = false; for x in 0 ..< n where q[row + x] != 0 { line = true; break }; if !line { continue }
                    for x in 0 ..< n { var v: Float = 0; let lo = max(0, x - r), hi = min(n - 1, x + r); if lo <= hi { for i in lo ... hi { v += q[row + i] * g[i - x + r] } }; o[x * m + y] = v } }
            } } }
            return out
        }
        a = pass(pass(a, w, h), h, w)
        let mask = Surface(w, h), d = mask.bytes; for i in 0 ..< w * h { d[i * 4 + 3] = UInt8(min(255, a[i].rounded())) }
        cairo_surface_mark_dirty(mask.raw); cairo_save(c); cairo_identity_matrix(c); cairo_set_source_rgba(c, s.color.r, s.color.g, s.color.b, s.color.a); cairo_mask_surface(c, mask.raw, 0, s.down); cairo_restore(c)
    }
    func fill(_ shape: Shape, _ paint: Paint, shadow: Shadow?) {
        cast(shadow) { $0.fill(shape, .color(RGBA(0, 0, 0)), shadow: nil) }; path(shape); source(paint); cairo_fill(c)
    }
    func stroke(_ shape: Shape, _ color: RGBA, width: Double) { path(shape); cairo_set_line_width(c, width); source(.color(color)); cairo_stroke(c) }
    func draw(_ picture: Surface, in b: Box, shadow: Shadow?) {
        cast(shadow) { $0.draw(picture, in: b, shadow: nil) }
        cairo_save(c); cairo_translate(c, b.x, b.y); cairo_scale(c, b.width / Double(picture.width), b.height / Double(picture.height))
        cairo_set_source_surface(c, picture.raw, 0, 0); let g = cairo_get_source(c); cairo_pattern_set_filter(g, CAIRO_FILTER_GOOD); cairo_pattern_set_extend(g, CAIRO_EXTEND_PAD)
        cairo_rectangle(c, 0, 0, Double(picture.width), Double(picture.height)); cairo_fill(c); cairo_restore(c)
    }
    func draw(_ bitmap: Bitmap, in box: Box) { draw(Surface(bitmap), in: box, shadow: nil) }
    func tile(_ bitmap: Bitmap, opacity: Double) {
        let s = Surface(bitmap); cairo_save(c); cairo_set_source_surface(c, s.raw, 0, 0); cairo_pattern_set_extend(cairo_get_source(c), CAIRO_EXTEND_REPEAT); cairo_paint_with_alpha(c, opacity); cairo_restore(c)
    }
    func clipped(to shape: Shape, _ body: () -> Void) { cairo_save(c); path(shape); cairo_clip(c); body(); cairo_restore(c) }
    func turned(around p: Point, by a: Double, _ body: () -> Void) { cairo_save(c); cairo_translate(c, p.x, p.y); cairo_rotate(c, a); body(); cairo_restore(c) }
    private func font(_ size: Double, _ w: Weight) { cairo_select_font_face(c, "Instrument Sans", CAIRO_FONT_SLANT_NORMAL, w == .bold ? CAIRO_FONT_WEIGHT_BOLD : CAIRO_FONT_WEIGHT_NORMAL); cairo_set_font_size(c, size) }
    func width(of text: String, size: Double, _ weight: Weight) -> Double { font(size, weight); var e = cairo_text_extents_t(); cairo_text_extents(c, text, &e); return e.x_advance }
    func write(_ text: String, at p: Point, size: Double, _ weight: Weight, _ color: RGBA) {
        let w = width(of: text, size: size, weight); source(.color(color)); cairo_move_to(c, p.x - w / 2, p.y); cairo_show_text(c, text)
    }
    func picture(width: Int, height: Int, _ body: (CairoBrush) -> Void) -> Surface { let s = Surface(width, height); body(CairoBrush(s)); cairo_surface_flush(s.raw); return s }
}
