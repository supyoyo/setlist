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
Decisions: Spotify only. No Spotify logo. Wallpapers keep album covers. The spin test starts first; making crates in the iPhone app may run alongside it. Up to five friends later. Nothing cringy.
Quality: beats speed. Run all tests after the last change and never loosen one. Look at real screenshots of every layout, lock and Home Screen, light and dark, small and large. Nothing in use gets worse; the owner stays signed in. Covers stay whole and untouched. Say what could not be tested on a real iPhone. Save after every change. If a problem fails three times, skip it and note why.

## Added December 27, 2026, approved by the owner and live on `main` (commit 7d6aea5)
To go back: commit dbba8f4.
1. **Save both**: one tap saves the lock and home screen pictures as a matching pair, with steps for setting each. Tests: `web/tests/both.py` (11 layouts from both screens), Spotify test 73 of 75. Not tested on a real iPhone: whether the share sheet saves both pictures at once, and the exact wording of Apple's wallpaper buttons.

2. **Top five** (layout `five`, the twelfth): the first album large, the next four beside it, and the first one's record below. On the Home Screen the covers run edge to edge. With fewer than five albums it shows the first cover and its record. It works alone and also under the iPhone app's Lock Screen card (`plan/old/IPHONE_CARD.md`). Tests: `web/tests/topfive.py`, `both.py` with 12 layouts, `verify_lock.py`, Spotify test 73 of 75. The other 11 layouts are laid out exactly as before in 3,168 cases.

## Live since December 27, 2026: Crate, an experiment
To go back: commit 7d6aea5 on `main`.
The thirteenth layout, a trial of `ideas/collection`. Lock Screen: one picture per album with a record colored from its cover; tapping the preview flips to the next. Save crate makes 6, 12 or 24 pictures for iPhone's Photo Shuffle set to On Tap. Home Screen: a collage of the same albums, the owner's choice as the default, or three shelves for 4 weeks, 6 months and 1 year with no album twice. The album on show has an Open in Spotify link. The other two periods are fetched from Spotify only when the shelves are shown; the permission is the same.
To pivot: everything sits between the two `Crate` marker comments in `web/index.src.html`, plus the lines that mention `crate`. Going back is reverting that one commit. Surprise me never picks it.
Tests: `web/tests/crate.py`, 0 problems; `both.py`, `topfive.py`, `verify_lock.py` pass; Spotify test 73 of 75; the first 11 layouts laid out exactly as before in 3,168 cases.
Not testable here: tapping with Photo Shuffle, sharing 12 or 24 pictures at once, and speed and memory on a real iPhone.

## Live since December 27, 2026: Crate becomes Dig
To go back: commit b6124e1 on `main`.
- Crate now shows an open crate at the bottom that stays still; each picture lifts out another album and leaves its slot empty, so the phone's own fade looks like flipping. The background follows the first album and does not change.
- The earlier look with the larger record is its own layout, Color vinyl (`vinyl`).
- Forgotten favorites: albums in the top 25 of the year that are missing from the last 4 weeks. 1 of 6, 3 of 12 or 5 of 24. The caption says so. A switch under Time range turns them off.
- Tests: `web/tests/crate.py` 0 problems, including that the crate and background match exactly between albums; the rest as before.

## Live since December 27, 2026: Crate's background follows the album
To go back: commit dbde580 on `main`.
On by default. The crate becomes plain wood and stays exactly the same in every picture, so the flipping illusion holds. A switch under Color, Change with each album, turns it off and brings back the crate in the background's own color. Tests: `web/tests/crate.py` checks both. The rest as before.

## Live since December 27, 2026: more for Crate
To go back: commit 477ee7f on `main`.

- Crate picker in place of the label by the sizes: Top albums, Dark covers, Warm covers, Cool covers, earlier months, friends' crates.
- Send this crate to a friend: the link itself holds up to 24 albums (id, picture, name, artist) after the #, so nothing is uploaded and no account is needed. It never holds the Client ID. Everything read from a link is checked. Friends' links can also be pasted, because links do not open inside a Home Screen web app.
- Earlier months: the app notes the top 12 of the last 4 weeks for each calendar month, on this iPhone only, whenever a Crate layout is opened. Spotify cannot show earlier months.
- In the app the record sinks into the crate and the next one rises. Not with Reduce Motion, and not on the demo's Lock Screen, because the iPhone uses its own transition there.
- A badge on Save crate counts albums that are new since the last save.
- A Lock Screen button that picks a record: Copy album links, and steps for a shortcut.
Tests: `web/tests/crates.py`. Not tested on a real iPhone: the record picker shortcut, opening Spotify from it, the speed of the animation, and sending a link.

## Live since December 27, 2026: Skip these steps next time
To go back: commit 477ee7f on `main`.

Under Save crate, folded steps for the Save to Setlist shortcut, which replaces the pictures in a Photos album. The owner tested the shortcut on a real iPhone. Step 4 of `IPHONE_PLAN.md` is the plan to run it weekly from the iPhone app.

## Tried and dropped
- Choosing the clock color without reading the picture back: same result in 1,148 cases, but no faster in the test browser. Look at speed again only with timings from a real iPhone.
- Big record, a wallpaper with only a blank record: dropped by the owner, because wallpapers keep album covers.

## Live since December 27, 2026: updates by themselves, and two fixes
To go back: commit b2173ae on `main`.
1. **New versions show up by themselves.** The build stamps a version. On opening, the app looks for a newer one: untouched, it reloads once; later, it shows "There is a new version of Setlist" with an Update button. Offline it says nothing, and it cannot reload in a loop. Works only from the version that contains it onward. Test: `web/tests/update.py`.
2. **Text no longer runs under the close button** in the sheets; it fades out above. Worst case before: the warning that the shortcut deletes the old crate.
3. **Vinyl view**: closing right after skipping no longer causes a hidden drawing error. Nothing was visible.

Checked on this build: all suites pass, Spotify test 73 of 75, 3,168 older layouts unchanged, no errors in 560 random taps including offline and full storage, and odd names, 24 albums and four screen sizes looked at. `web/tests/api_test_v2.py` now tests this source by default. Not tested on a real iPhone: how the reload feels when opening from the Home Screen.

## For the iPhone app
`IPHONE_PLAN.md` is the only plan. `iphone/CrateKit` is tested Swift code that makes the same crates as the web app.

## On `next`, waiting for the owner's OK: the full set from the app
To go back once live: the commit that is the head of `main` before it.
Home Screens for a crate: **Expanded** (default), **Dock** (phones with a tall screen), **Collage**, **Shelves**. A tap on the cover in the preview changes it. A color picked by hand reaches the top of the expanded wall. Save crate makes the Lock Screen pictures and the matching Home Screen, saved with two buttons, because the shortcut puts everything shared into the shuffle album. If the Home picture fails, the Lock pictures can still be saved.
Tests: `web/tests/homes.py`, and all others. `crate.py` now closes the sheet in the middle of slowed-down work: before, a fast run finished first and nothing was interrupted. Read the exit codes: a crashed test prints no FAIL line.
Known: Light, Paper and White still give a dark expanded wall, so that app names stay readable. At 320x568 the side buttons can touch the header with Color or Albums open.
Not tested on a real iPhone: speed and memory in Safari, Save Image from the share sheet, the exact place of the dock, dark app names.
