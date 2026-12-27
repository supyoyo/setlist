#!/usr/bin/env python3
"""Draws the record, the app icon and the spin fonts for the Setlist widget test.

Everything here is original. The fonts hold one picture of the label print per digit,
so the system's own timer text can step through them.

    pip install numpy pillow fonttools
    python3 tools/make_assets.py          # run from the ios folder
"""
import json, math, os, sys
import numpy as np
from PIL import Image
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "Shared", "Assets.xcassets")
FONTS = os.path.join(ROOT, "Fonts")

LABEL = 0.330                    # label width as a share of the record
BLUE, CREAM = (44, 84, 196), (247, 238, 219)
EM = 16000                       # large grid, so hairlines stay fine
SECONDS_PER_TURN = 10

# ---------------------------------------------------------------- pictures

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def polar(n):
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n - 0.5
    return np.hypot(x, y) * 2, np.arctan2(y, x)      # radius 0..1, angle

def groove_bands(r):
    """1 inside a groove band, 0 in the quiet gaps between songs."""
    b = np.ones_like(r)
    for gap in (0.50, 0.615, 0.735, 0.85):
        b *= 1 - np.exp(-((r - gap) / 0.0065) ** 2)
    return b * ss(0.385, 0.40, r) * (1 - ss(0.955, 0.965, r))

def light(a):
    """Two opposite highlights that stay put while the record turns."""
    c = np.cos(a - math.radians(-52))
    return np.abs(c) ** 46 * 0.85 + np.abs(c) ** 9 * 0.24 + np.abs(np.cos(a - math.radians(18))) ** 60 * 0.13

def disc(n, up=3):
    m = n * up
    r, a = polar(m)
    px = 2 / n
    bands = groove_bands(r)
    fine = 0.5 + 0.5 * np.sin(r * 2 * math.pi * 74)
    fine = fine * 0.6 + 0.4 * (0.5 + 0.5 * np.sin(r * 2 * math.pi * 31 + 1))
    v = 17 + 5 * bands * fine + 7 * (1 - bands) * ss(0.36, 0.4, r)
    v = v + light(a) * (70 + 105 * bands * (0.55 + 0.45 * fine)) * ss(LABEL, LABEL + .07, r) * (1 - 0.35 * r)
    rim = np.exp(-((r - 0.984) / 0.010) ** 2)
    v = v + rim * (34 + 60 * np.clip(-np.sin(a - .4), 0, 1))
    rgb = np.stack([v * 1.0, v * 0.995, v * 1.03], -1)
    lab = 1 - ss(LABEL - px, LABEL, r)
    shade = 1 - 0.10 * ss(LABEL * .82, LABEL, r)
    rgb = rgb * (1 - lab[..., None]) + np.array(BLUE) * shade[..., None] * lab[..., None]
    alpha = 1 - ss(1 - 1.5 * px, 1, r)
    return down(np.dstack([rgb, alpha * 255]), n)

def glass(n, up=3):
    """Version for tinted and clear Home Screens, where iOS keeps only transparency."""
    m = n * up
    r, a = polar(m)
    px = 2 / n
    bands = groove_bands(r)
    al = 0.15 + 0.10 * (1 - bands) * ss(0.36, 0.4, r) * (1 - ss(.95, .96, r)) + 0.17 * light(a)
    al = np.where(r > 0.968, 0.45, al)
    al = np.where(r < LABEL, 0.24, al)
    al = al * (1 - ss(1 - 1.5 * px, 1, r)) * ss(0.028, 0.028 + px, r)
    return down(np.dstack([np.full((m, m, 3), 255.0), al * 255]), n)

def top(n, up=3):
    """Sits above the turning print: spindle hole and a still sheen on the label."""
    m = n * up
    r, a = polar(m)
    px = 2 / n
    sheen = 0.20 * np.abs(np.cos(a - math.radians(-52))) ** 5 * (1 - ss(LABEL - px, LABEL, r))
    hole = 1 - ss(0.030 - px / 2, 0.030 + px / 2, r)
    ring = np.exp(-((r - 0.036) / 0.006) ** 2) * 0.35
    al = np.maximum(np.maximum(sheen, ring * (1 - hole)), hole)
    dark = np.maximum(hole, np.where(ring > sheen, 1, 0))
    rgb = np.where(dark[..., None] > 0.5, 14.0, 255.0) * np.ones(3)
    return down(np.dstack([rgb, al * 255]), n)

def down(arr, n):
    a = arr[..., 3:] / 255
    k = arr.shape[0] // n
    pre = np.dstack([arr[..., :3] * a, a]).reshape(n, k, n, k, 4).mean((1, 3))
    out = np.dstack([pre[..., :3] / np.maximum(pre[..., 3:], 1e-6), pre[..., 3:] * 255])
    return Image.fromarray(np.clip(out + .5, 0, 255).astype("uint8"), "RGBA")

def print_image(n, deg, up=4):
    """The label print as a picture, for the icon."""
    from PIL import ImageDraw
    m = n * up
    im = Image.new("RGBA", (m, m), CREAM + (0,)); d = ImageDraw.Draw(im)
    R = PRINT_R * m; c = m / 2
    d.pieslice([c - R, c - R, c + R, c + R], 180 + deg, 360 + deg, fill=CREAM + (255,))
    t = math.radians(90 + deg); q = DOT_R * m
    x, y = c + DOT_AT * m * math.cos(t), c + DOT_AT * m * math.sin(t)
    d.ellipse([x - q, y - q, x + q, y + q], fill=CREAM + (255,))
    return im.resize((n, n), Image.LANCZOS)

def icon():
    n = 1024
    y, x = np.mgrid[0:n, 0:n] / n
    bg = np.array([240, 226, 205]) * (1 - y[..., None]) + np.array([226, 205, 178]) * y[..., None]
    im = Image.fromarray(bg.astype("uint8")).convert("RGBA")
    from PIL import ImageFilter
    s = 800; o = (n - s) // 2
    d = disc(s, 2)
    sh = Image.new("RGBA", (n, n), (70, 40, 20, 0))
    sh.paste((70, 40, 20, 110), (o, o + 22), d.getchannel("A"))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
    for layer in (d, print_image(s, -28), top(s, 2)):
        im.alpha_composite(layer, (o, o))
    return im.convert("RGB")

def save_set(name, im):
    d = os.path.join(ASSETS, name + ".imageset"); os.makedirs(d, exist_ok=True)
    im.save(os.path.join(d, name + ".png"), optimize=True)
    json.dump({"images": [{"filename": name + ".png", "idiom": "universal"}],
               "info": {"author": "xcode", "version": 1}}, open(os.path.join(d, "Contents.json"), "w"), indent=2)

# ------------------------------------------------------------------- fonts
PRINT_R, DOT_AT, DOT_R = 0.148, 0.088, 0.0115      # shares of the record's width
K = 0.5522847498

def new_pen():
    g = TTGlyphPen(None)
    return g, Cu2QuPen(g, max_err=1.0, reverse_direction=True)

def place(deg):
    """Record coordinates (centre 0,0, y up) to the em square, turned clockwise."""
    t = -math.radians(deg); c, s = math.cos(t), math.sin(t)
    return lambda x, y: ((x * c - y * s + .5) * EM, (x * s + y * c + .5) * EM)

def arc(pen, P, r, a0, a1, steps):
    da = (a1 - a0) / steps; k = 4 / 3 * math.tan(da / 4)
    for i in range(steps):
        u, v = a0 + i * da, a0 + (i + 1) * da
        cu, su, cv, sv = math.cos(u), math.sin(u), math.cos(v), math.sin(v)
        pen.curveTo(P(r * (cu - k * su), r * (su + k * cu)), P(r * (cv + k * sv), r * (sv - k * cv)), P(r * cv, r * sv))

def label_print(deg):
    g, pen = new_pen(); P = place(deg)
    pen.moveTo(P(PRINT_R, 0)); arc(pen, P, PRINT_R, 0, math.pi, 4); pen.closePath()       # cream half
    D = lambda x, y: P(x, y - DOT_AT)
    pen.moveTo(D(DOT_R, 0)); arc(pen, D, DOT_R, 0, 2 * math.pi, 4); pen.closePath()       # small dot
    for at in (22, 202):                                                                 # faint groove marks
        for r, half, w in ((0.268, 13, .00034), (0.338, 9, .00034), (0.408, 11, .00034)):
            a0, a1 = math.radians(at - half), math.radians(at + half)
            pen.moveTo(P((r + w) * math.cos(a0), (r + w) * math.sin(a0))); arc(pen, P, r + w, a0, a1, 2)
            pen.lineTo(P((r - w) * math.cos(a1), (r - w) * math.sin(a1))); arc(pen, P, r - w, a1, a0, 2)
            pen.closePath()
    return g.glyph()

def square():
    g = TTGlyphPen(None)
    g.moveTo((0, 0)); g.lineTo((0, EM)); g.lineTo((EM, EM)); g.lineTo((EM, 0)); g.closePath()
    return g.glyph()

DIGITS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]

def font(name, pictures):
    """pictures: digit -> glyph. Missing digits are empty. Only the last character of a timer shows."""
    empty = lambda: TTGlyphPen(None).glyph()
    order = [".notdef", "nothing", "colon", "space"] + DIGITS
    glyphs = {n: empty() for n in order}
    for k, g in pictures.items(): glyphs[DIGITS[k]] = g
    fb = FontBuilder(EM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({0x20: "space", 0x3A: "colon", **{0x30 + i: d for i, d in enumerate(DIGITS)}})
    fb.setupGlyf(glyphs)
    glyf = fb.font["glyf"]
    fb.setupHorizontalMetrics({n: (EM if n in DIGITS else 0, getattr(glyf[n], "xMin", 0) if glyf[n].numberOfContours else 0) for n in order})
    fb.setupHorizontalHeader(ascent=EM, descent=0, lineGap=0)
    fb.setupNameTable({"familyName": name, "styleName": "Regular", "uniqueFontIdentifier": name + " 1.0",
                       "fullName": name, "psName": name, "version": "Version 1.0",
                       "copyright": "Drawn by tools/make_assets.py for Setlist"})
    fb.setupOS2(sTypoAscender=EM, sTypoDescender=0, sTypoLineGap=0, usWinAscent=EM, usWinDescent=0, sxHeight=EM // 2, sCapHeight=EM)
    fb.setupPost(isFixedPitch=0)
    addOpenTypeFeaturesFromString(fb.font, """
        languagesystem DFLT dflt; languagesystem latn dflt;
        @any = [zero one two three four five six seven eight nine colon];
        lookup HIDE { sub @any by nothing; } HIDE;
        feature ccmp { sub @any' lookup HIDE @any; } ccmp;
    """)
    fb.font["head"].created = fb.font["head"].modified = 3849984000      # keeps rebuilds identical
    fb.font.recalcTimestamp = False
    fb.save(os.path.join(FONTS, name + ".ttf"))

def fonts():
    os.makedirs(FONTS, exist_ok=True)
    for f in os.listdir(FONTS):
        if f.endswith(".ttf"): os.remove(os.path.join(FONTS, f))
    font("SetlistBlink", {k: square() for k in range(0, 10, 2)})
    names = ["SetlistBlink"]
    for fps in (8, 15):
        for i in range(fps * 2):                    # each layer owns one instant in every two seconds
            name = f"SetlistTurn{fps}x{i:02d}"
            font(name, {k: label_print(360 / SECONDS_PER_TURN * (k + i / fps)) for k in range(0, 10, 2)})
            names.append(name)
    return names

if __name__ == "__main__":
    save_set("Record", disc(480)); save_set("RecordGlass", glass(480)); save_set("RecordTop", top(480))
    d = os.path.join(ROOT, "App", "Assets.xcassets", "AppIcon.appiconset"); os.makedirs(d, exist_ok=True)
    icon().save(os.path.join(d, "AppIcon.png"), optimize=True)
    json.dump({"images": [{"filename": "AppIcon.png", "idiom": "universal", "platform": "ios", "size": "1024x1024"}],
               "info": {"author": "xcode", "version": 1}}, open(os.path.join(d, "Contents.json"), "w"), indent=2)
    for p in (ASSETS, os.path.join(ROOT, "App", "Assets.xcassets")):
        json.dump({"info": {"author": "xcode", "version": 1}}, open(os.path.join(p, "Contents.json"), "w"), indent=2)
    print(len(fonts()), "fonts written")
