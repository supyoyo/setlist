# CrateKit

The heart of Setlist for iPhone, in plain Swift: colors from covers, colored records, layouts, which albums go in a crate, crate links, monthly notes, and Spotify. It draws the same wallpapers as the web app.

- `swift test` compares every number with the web app's own (`../fixtures`). On a Mac it also draws all 14 wallpapers and 12 records and compares the pictures.
- On Linux, `swift run -c release CrateCheck ../fixtures <folder>` does the picture check with cairo (`apt install libcairo2-dev libjpeg-dev`, and the Instrument Sans font).

**Tested on Linux (Dec 27, 2026):** 16 of 16 tests, and all 26 pictures match. **Not compiled yet:** `CoreGraphicsBrush.swift`, `PictureTests.swift` and the part of `Spotify.swift` that needs CryptoKit, because they only exist on Apple systems. Start there.

```swift
let items = zip(crate.albums, covers).map { CratePainter<CoreGraphicsBrush>.Item(album: $0, cover: $1, color: CoverColor(cover: Bitmap($1))) }
let brush = CoreGraphicsBrush(width: 1179, height: 2556)
CratePainter(size: Size(1179, 2556), items: items).lock(0, on: brush)      // or .home(on: brush)
let picture = brush.image
```

Work off the main thread, one picture at a time, and work out each `CoverColor` once. Covers are never cropped or changed. If the design changes on the web, run `../make_fixtures.py` and `../make_logic_fixture.py` again. Never loosen a limit to make a test pass.
