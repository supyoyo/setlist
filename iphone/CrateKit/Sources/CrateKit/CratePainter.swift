import Foundation

/// Draws the crate wallpapers. The numbers come from web/index.src.html: paint, paintGround, drawCrate, pressing and planks.
public struct CratePainter<B: Brush> {
    public struct Item { public var album: Album; public var cover: B.Picture; public var color: CoverColor
        public init(album: Album, cover: B.Picture, color: CoverColor) { (self.album, self.cover, self.color) = (album, cover, color) } }
    public struct Look: Sendable {
        public var style = Style.crate, background = Background.deep, gradient = true
        /// The background follows the album on show, behind a wooden crate that never changes. Off: one background, and a crate in its color.
        public var followsAlbum = true
        public init(style: Style = .crate, background: Background = .deep, gradient: Bool = true, followsAlbum: Bool = true) { (self.style, self.background, self.gradient, self.followsAlbum) = (style, background, gradient, followsAlbum) }
    }

    let size: Size, items: [Item], look: Look
    private var grain: Bitmap
    public init(size: Size, items: [Item], look: Look = Look()) {
        (self.size, self.items, self.look) = (size, items, look)
        var dice = Dice(7), noise = Bitmap(width: 256, height: 256)
        for i in stride(from: 0, to: noise.pixels.count, by: 4) { let v = UInt8((dice.roll() + dice.roll()) * 127.5); noise.pixels[i] = v; noise.pixels[i + 1] = v; noise.pixels[i + 2] = v; noise.pixels[i + 3] = 255 }
        grain = noise
    }

    private var W: Double { size.width }
    private var H: Double { size.height }
    static var wood: LCH { LCH(0.45, 0.062, 62) }

    /// The Lock Screen picture for one album
    public func lock(_ index: Int, on brush: B) {
        let item = items[index], tile = Layout.lock(look.style, size), dig = look.style == .crate
        let base = (dig && !look.followsAlbum ? items[0] : item).color.ground(look.background)
        ground([tile], base, on: brush)
        if dig { crate(tile, taken: index, look.followsAlbum ? Self.wood : base, wood: look.followsAlbum, on: brush) }
        frame(tile, item, base, on: brush)
    }

    /// The Home Screen picture: every cover once
    public func home(on brush: B) {
        guard let first = items.first else { return }
        let tiles = Layout.collage(items.count, size)
        ground(tiles, first.color.ground(look.background), on: brush)
        func snap(_ v: Double, _ end: Double) -> Double { let r = (v + 1e-4).rounded(); return r < 2 ? 0 : end - r < 2 ? end : r }      // no hairline of ground at the edge
        for (t, item) in zip(tiles, items) { let x = snap(t.x, W), y = snap(t.y, H); brush.draw(item.cover, in: Box(x, y, snap(t.x + t.side, W) - x, snap(t.y + t.side, H) - y), shadow: nil) }
    }

    // MARK: Background

    private func ground(_ tiles: [Tile], _ base: LCH, on brush: B) {
        let all = Shape.box(Box(0, 0, W, H)); brush.fill(all, base.lab.rgb); guard look.gradient else { return }
        let L = base.l, C = base.c, h = base.h, dark = L < pale
        let top = tiles.map(\.y).min().map { min(H * 0.6, $0) } ?? H * 0.6, end = tiles.map { $0.y + $0.side }.max().map { max(H * 0.6, $0) } ?? H * 0.6
        let lit = L < 0.03 ? LCH(0.17, 0, h) : dark ? LCH(L > 0.42 ? max(L, min(L + 0.085, 0.53)) : L + 0.085, min(C * 1.25, max(C, 0.17)), h) : LCH(min(1, L + 0.03), C > 0.07 ? C : C * 0.8, h)
        let far = L < 0.03 ? base : dark ? LCH(L * 0.88, C * 0.9, h) : LCH(max(min(L, 0.6), L - 0.03), C > 0.07 ? C : C * 1.12, h)
        func mix(_ u: Double) -> RGBA { let u = u * u * (3 - 2 * u); return LCH(far.l + (lit.l - far.l) * u, far.c + (lit.c - far.c) * u, h).lab.rgb }
        if tiles.contains(where: \.framed) {
            brush.fill(all, .radial(center: Point(W / 2, (top + end) / 2 - H * 0.03), inner: 0, outer: H * 0.62, squash: 0.82, (0 ... 24).map { (Double($0) / 24, mix(1 - Double($0) / 24)) }))
        } else {
            let a = max(top / H, 0.15), b = (tiles.map { $0.y + $0.side }.max() ?? H) / H; var stops = (0 ... 20).map { (a * Double($0) / 20, mix(Double($0) / 20)) }
            if b < 0.95 { for i in stride(from: 20, through: 0, by: -1) { stops.append((1 - (1 - b) * Double(i) / 20, mix(Double(i) / 20))) } }
            brush.fill(all, .linear(from: Point(0, 0), to: Point(0, H), stops))
        }
        brush.tile(grain, opacity: 0.028)            // stops banding
    }

    // MARK: Cover and record

    private func frame(_ t: Tile, _ item: Item, _ base: LCH, on brush: B) {
        let pt = W / 390, box = Box(t.x, t.y, t.side, t.side), corner = min(pt * 3.5, t.side * 0.035), shape = Shape.rounded(box, corner)
        if let d = t.disc { brush.draw(record(item, size: min(1100, Int((W * 0.79).rounded())), on: brush), in: Box(d.x - d.r, d.y - d.r, d.r * 2, d.r * 2), shadow: Shadow(color: .black(0.42), blur: W * 0.045, down: W * 0.018)) }
        let tone = base.l > 0.02 ? base : LCH(0.02, 0, 0), dark = base.l < pale, k = t.side / 240, ink = LCH(tone.l * 0.16, tone.c * 0.5, tone.h).lab.rgb
        let under = Shape.rounded(Box(t.x + 2 * k, t.y + 2 * k, t.side - 4 * k, t.side - 4 * k), 8 * k)
        brush.fill(under, .color(ink), shadow: Shadow(color: ink.opacity(dark ? 0.5 : 0.24), blur: 54 * k, down: 20 * k))
        brush.fill(under, .color(ink), shadow: Shadow(color: ink.opacity(dark ? 0.4 : 0.2), blur: 14 * k, down: 4 * k))
        brush.stroke(shape, dark ? .white(0.1) : .black(0.09), width: pt * 0.7)          // so dark covers keep their edge
        brush.clipped(to: shape) { brush.draw(item.cover, in: box, shadow: nil) }
    }

    /// The colored record of one album. The same album always gets the same record.
    public func record(_ item: Item, size n: Int, on brush: B) -> B.Picture {
        brush.picture(width: n, height: n) { x in
            let S = Double(n), R = S / 2, mid = Point(R, R), all = Shape.box(Box(0, 0, S, S)), p = item.color.palette
            let seed = Pressing.seed(name: item.album.name, artist: item.album.artist), style = Pressing(seed: seed); var dice = Dice(seed)
            x.clipped(to: .circle(mid, R - 1)) {
                switch style {
                case .split:
                    let turn = -0.2 - dice.roll() * 0.8; x.fill(all, p[0].rgb); x.turned(around: mid, by: turn) { x.fill(.box(Box(-R, 0, S, R)), p[1].rgb) }
                case .clear:
                    x.fill(all, Lab(max(0.42, min(0.74, p[0].l)), p[0].a, p[0].b).rgb)
                    x.fill(all, .radial(center: mid, inner: R * 0.3, outer: R, squash: 1, [(0, .white(0.2)), (0.8, .white(0)), (0.8, .black(0)), (1, .black(0.28))]))
                case .splatter:
                    x.fill(all, p[0].rgb)
                    for _ in 0 ..< 150 {
                        let color = p[1 + Int(dice.roll() * Double(p.count - 1))].rgb, turn = dice.roll() * 7, far = R * (0.36 + dice.roll() * 0.6), long = R * (0.02 + pow(dice.roll(), 3) * 0.32), wide = R * (0.004 + pow(dice.roll(), 2) * 0.028)
                        x.turned(around: mid, by: turn) { x.fill(.ellipse(Box(far - long, -wide, long * 2, wide * 2)), color) }
                    }
                case .marble, .smoke:
                    x.draw(Pressing.swirl(size: 420, palette: p, smoke: style == .smoke, dice: &dice), in: Box(0, 0, S, S))
                }
            }
            var q = R * 0.4, k = 0
            while q < R * 0.965 { if k % 21 == 20 { x.stroke(.circle(mid, q), .black(0.34), width: S / 230) } else { x.stroke(.circle(mid, q), k % 2 == 1 ? .black(0.13) : .white(0.1), width: S / 900) }; q += S / 300; k += 1 }
            x.stroke(.circle(mid, R - S / 260), .white(0.3), width: S / 260)
            x.draw(Pressing.sheen(size: n), in: Box(0, 0, S, S))
            let label = R * 0.34, dark = p[0].l < 0.5, light = RGBA.bytes(243, 239, 230), deep = RGBA.bytes(23, 24, 28), ink = dark ? deep : light
            x.fill(.circle(mid, label), dark ? light : deep)
            let names = Self.lines(item.album.name, width: label * 1.4, most: 2) { x.width(of: $0, size: label * 0.19, .bold) }
            for (i, line) in names.enumerated() { x.write(line, at: Point(R, R - label * (0.2 + 0.22 * Double(names.count - 1 - i))), size: label * 0.19, .bold, ink) }
            if !item.album.artist.isEmpty, let line = Self.lines(item.album.artist, width: label * 1.35, most: 1, measure: { x.width(of: $0, size: label * 0.15, .medium) }).first { x.write(line, at: Point(R, R + label * 0.5), size: label * 0.15, .medium, ink) }
            x.fill(.circle(mid, label * 0.08), .bytes(11, 11, 13))
        }
    }

    // MARK: Crate

    private func crate(_ t: Tile, taken: Int, _ base: LCH, wood: Bool, on x: B) {
        let u = W / 393, L = base.l, C = base.c, h = base.h, dark = L < pale, y0 = t.y + t.side + 32 * u, y1 = H - 142 * u, n = items.count, step = (y1 - y0 - 20 * u) / Double(n)
        func tone(_ d: Double) -> RGBA { LCH(max(0, min(1, L < 0.05 ? 0.13 + d * 0.9 : dark ? L + d : L - d)), C, h).lab.rgb }
        func p(_ a: Double, _ b: Double) -> Point { Point(a * u, b) }
        let deep = (dark ? LCH(L * 0.45, C * 0.7, h) : LCH(max(0.16, L - 0.62), C * 0.8, h)).lab.rgb, side = tone(0.09)
        x.fill(.polygon([p(62, y0 + 6 * u), p(331, y0 + 6 * u), p(377, y1 + 4 * u), p(16, y1 + 4 * u)]), deep)
        x.fill(.polygon([p(54, y0), p(62, y0 + 6 * u), p(26, y1 + 4 * u), p(14, y1 + 4 * u)]), side)
        x.fill(.polygon([p(339, y0), p(331, y0 + 6 * u), p(367, y1 + 4 * u), p(379, y1 + 4 * u)]), side)
        x.fill(.box(Box(54 * u, y0 - 2 * u, 285 * u, 8 * u)), side)
        for (i, item) in items.enumerated() where i != taken {               // the album on show leaves its place empty
            let y = y0 + 17 * u + Double(i) * step, half = (127 + 39 * (n > 1 ? Double(i) / Double(n - 1) : 0.5)) * u, left = W / 2 - half, pal = item.color.palette
            x.fill(.box(Box(left - u, y - 2.5 * u, half * 2 + 2 * u, 2.5 * u)), .black(0.4))
            x.fill(.box(Box(left, y, half * 2, step + 4 * u)), pal[0].rgb)
            x.fill(.box(Box(left, y, half * 2, max(1, 1.2 * u))), .white(0.32))
            if step > 8 * u { x.fill(.box(Box(left, y + 4 * u, half * 2, 2 * u)), pal[1].rgb) }
        }
        let front = Shape.rounded(Box(8 * u, y1, 377 * u, H - y1 + 20 * u), 6 * u)
        x.fill(front, .linear(from: Point(0, y1), to: Point(0, H), [(0, tone(0.16)), (0.05, tone(0.11)), (1, tone(0.02))]), shadow: Shadow(color: .black(0.45), blur: 14 * u, down: -3 * u))
        if wood {
            x.clipped(to: front) {
                planks(Box(8 * u, y1, (377 * u).rounded(), (H - y1).rounded()), on: x)
                x.fill(.box(Box(0, y1, W, H - y1)), .linear(from: Point(0, y1), to: Point(0, H), [(0, .bytes(255, 230, 190, 0.3)), (0.025, .bytes(255, 230, 190, 0.06)), (0.5, .bytes(255, 230, 190, 0)), (0.5, .black(0)), (1, .black(0.34))]))
            }
        }
        x.fill(.rounded(Box(144 * u, H - 86 * u, 105 * u, 28 * u), 14 * u), deep)
    }

    /// Two planks with grain. Always the same lines, so the crate stays still from one picture to the next.
    private func planks(_ b: Box, on x: B) {
        var dice = Dice(41); let w = b.width, h = b.height, cut = (h * 0.5).rounded(), wood = Self.wood
        for (y, t) in [(0.0, 0.0), (cut, -0.022)] {
            x.fill(.box(Box(b.x, b.y + y, w, h - y)), LCH(wood.l + t, wood.c, wood.h).lab.rgb)
            for _ in 0 ..< 46 {
                let y0 = b.y + y + dice.roll() * (y > 0 ? h - cut : cut), a = (dice.roll() - 0.5) * h * 0.05, dark = dice.roll() < 0.62
                let color: RGBA = dark ? .bytes(30, 12, 0, 0.04 + dice.roll() * 0.13) : .bytes(255, 225, 180, 0.02 + dice.roll() * 0.06), width = h * (0.003 + dice.roll() * 0.012)
                x.stroke(.curve(Point(b.x, y0), Point(b.x + w * 0.3, y0 + a), Point(b.x + w * 0.65, y0 - a), Point(b.x + w, y0 + a * 0.4)), color, width: width)
            }
        }
        x.fill(.box(Box(b.x, b.y + cut - h * 0.008, w, h * 0.016)), .bytes(20, 8, 0, 0.55)); x.fill(.box(Box(b.x, b.y + cut + h * 0.008, w, h * 0.007)), .bytes(255, 225, 180, 0.16))
    }

    // MARK: Words

    /// Wraps into at most `most` even lines, and shortens the last one if it must
    static func lines(_ text: String, width: Double, most: Int, measure: (String) -> Double) -> [String] {
        let words = text.split(whereSeparator: \.isWhitespace).map(String.init); if words.isEmpty { return [] }
        func wrap(_ room: Double) -> [String] { var out = [""]; for w in words { let next = out[out.count - 1].isEmpty ? w : out[out.count - 1] + " " + w; if out[out.count - 1].isEmpty || measure(next) <= room { out[out.count - 1] = next } else { out.append(w) } }; return out }
        var out = wrap(width)
        if out.count == 2 && most > 1 { var r = width * 0.95; while r > width * 0.5 { let even = wrap(r); if even.count > 2 { break }; if even.allSatisfy({ measure($0) <= width }) { out = even }; r -= width * 0.05 } }
        let cut = out.count > most; var kept = Array(out.prefix(most)); if cut { kept[most - 1] += "…" }
        return kept.map { line in
            if measure(line) <= width { return line }
            var k = line.hasSuffix("…") ? String(line.dropLast()) : line; while k.count > 1 && measure(k + "…") > width { k.removeLast() }
            if let space = k.lastIndex(of: " "), Double(k.distance(from: k.startIndex, to: space)) > Double(k.count) * 0.6 { k = String(k[..<space]) }
            return k.trimmingCharacters(in: .whitespaces) + "…"
        }
    }
}
