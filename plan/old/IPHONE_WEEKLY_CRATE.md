# The weekly crate (for the iPhone app)
> Older note, kept for its details. Follow `IPHONE_PLAN.md`.
Wanted by the owner on December 27, 2026: a fresh crate every week without tapping anything. Do this after the Home Screen widget works. It needs nothing from `IPHONE_CARD.md`, which is an older idea for the Lock Screen and now comes later, if at all.

## What already works without the app
The owner tested this on a real iPhone: Setlist makes the crate pictures, the share menu runs a shortcut called Save to Setlist, and it replaces the pictures in a Photos album called Setlist. The shortcut is: receive from the share sheet, stop if there is no input; Find Photos where Album is Setlist; Delete Photos; save Shortcut Input to Setlist. Photo Shuffle uses the album, set to On Tap. Still to confirm: that the wallpaper picks up new pictures in the album by itself.

## What to build
1. An App Intent, "Make a new crate", that gets the current albums from Spotify, draws the pictures and returns them as image files, so a shortcut can pass them on. A choice of 6, 12 or 24, default 12.
2. The same pictures as the web app: layout `crate` in `web/index.src.html`, on `main` and `next` (`crateLook`, `drawCrate`, `pressing`, `paletteOf`, `inCrate`, `forgotten`). Covers whole and untouched. The wooden crate must be identical in every picture. Compare against web output for the same albums, at the iPhone's own screen size.
3. An owner's guide inside the app for the automation: Shortcuts, Automation, Time of Day, weekly, Run Immediately, then the shortcut: Make a new crate, Find Photos where Album is Setlist, Delete Photos, Save to Photo Album.

## Find out first, on a real iPhone, and report plainly
- Does Delete Photos wait for a tap when an automation runs with the iPhone locked? If so, try the app managing its own album with PhotoKit: taking old pictures out of the album instead of deleting them from the library. Say what that leaves behind in the library.
- Is there enough time and memory in an App Intent to draw 12 full-size pictures? If not, draw them earlier in the background and let the intent hand them over.
- Does Photo Shuffle notice that the album changed, and how soon?
- What happens when Spotify needs signing in again? Keep last week's crate and show one clear notice. Never leave the album empty: make the new pictures before the old ones are removed.

## Rules
Never delete anything outside the Setlist album. No app may set the wallpaper itself; do not look for a way around that. No Spotify logo. Nothing goes to TestFlight unless the owner asks. If the same problem fails three times, skip it and note why.
