# Web app: where it stands
Updated December 27, 2026.

- `web/index.src.html` is the source, `web/covers.js` the sample art. `python3 web/build.py` joins them into `web/dist/index.html`, the one file that goes live as `index.html` on `main`.
- This source holds the redesign (12 layouts, full-page Home Screen, new backgrounds, Vinyl view) with every tester's fixes applied.
- Spotify test (`web/tests/api_test_v2.py`): 73 of 75 is a pass. Two failures are expected: "page 2 fails" (expects 50 albums, the app loads 45 on purpose) and "storage blocked: sign-in" (cannot work without storage). The expected album count in "connected" went from 20 to 24 with the owner's approval, because Ranked now shows 24.
- The test files use paths from the workspace they were written in.
- Fixed since the testers finished: one stuck cover no longer holds up the screen, and a damaged setup step no longer opens an empty Connect sheet.
- Live on `main` since December 27, 2026. The version before it is commit bbdbd9b, to go back to if needed.
- Improvement 1, live: the preview no longer sits under the side buttons on computers and iPads. No other change was clearly worth making without the owner trying it first.

## Working rules from the owner
Hands-off; make reasonable choices; stop only for money, things that cannot be undone, or a login. Put the update live only if it passes; check the live site after; put the old version back if it is broken. Then up to five small improvements: fixes can go live once they pass, design changes go on a `next` branch with before and after pictures for approval.
Decisions: Spotify only. No Spotify logo. Wallpapers keep album covers. Spin test before the full iPhone app. Up to five friends later. Nothing cringy.
Quality: beats speed. Run all tests after the last change and never loosen one. Look at real screenshots of every layout, lock and Home Screen, light and dark, small and large. Nothing in use gets worse; the owner stays signed in. Covers stay whole and untouched. Say what could not be tested on a real iPhone. Save after every change. If a problem fails three times, skip it and note why.

## Added December 27, 2026, approved by the owner and live on `main` (commit 7d6aea5)
To go back: commit dbba8f4.
1. **Save both**: one tap saves the lock and home screen pictures as a matching pair, with steps for setting each. Tests: `web/tests/both.py` (11 layouts from both screens), Spotify test 73 of 75. Not tested on a real iPhone: whether the share sheet saves both pictures at once, and the exact wording of Apple's wallpaper buttons.

2. **Top five** (layout `five`, the twelfth): the first album large, the next four beside it, and the first one's record below. On the Home Screen the covers run edge to edge. With fewer than five albums it shows the first cover and its record. It works alone and also under the iPhone app's Lock Screen card (`IPHONE_CARD.md`). Tests: `web/tests/topfive.py`, `both.py` with 12 layouts, `verify_lock.py`, Spotify test 73 of 75. The other 11 layouts are laid out exactly as before in 3,168 cases.

## Tried and dropped
- Choosing the clock color without reading the picture back: same result in 1,148 cases, but no faster in the test browser. Look at speed again only with timings from a real iPhone.
- Big record, a wallpaper with only a blank record: dropped by the owner, because wallpapers keep album covers.
