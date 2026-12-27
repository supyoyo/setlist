# The Lock Screen card (for the iPhone app)
> Older note, kept for its details. Follow `IPHONE_PLAN.md`.
Decided by the owner on December 27, 2026. The wallpaper is the Top five layout and is complete without the card. A Live Activity card on the Lock Screen flips through the same five albums. Do this after the Home Screen widget no longer crashes.

## The card
- A Live Activity, Lock Screen presentation, at most 160 pt tall. Corner margins 14 pt.
- Left: the album cover, 132 pt square, whole and untouched, 8 pt corners.
- Right: album name (17 pt bold, two lines at most), artist (14 pt), and below them a row of the five top albums as 32 pt covers, each with a tap area of at least 40 by 44 pt. The chosen one has a white outline.
- Card color: the wallpaper's ground color, a step darker. It keeps that color when the album changes, since the wallpaper cannot change with it.
- Tapping a small cover shows that album. Use `Button` with a `LiveActivityIntent`. Let the system animate the change.
- Tapping the big cover opens the album in Spotify, through the app if a direct link is not possible.
- The other presentations Apple requires (compact, minimal, expanded): keep them small, a tiny cover and nothing else.

## Limits to respect
- A Live Activity has no network access. The app saves the five covers to the shared App Group container beforehand, scaled to the size shown. Attributes and state together stay under 4 KB, so pass album ids, never pictures.
- It is active for 8 hours and leaves the Lock Screen after 12 at most. The app needs a clear "Show on Lock Screen" button, and an App Shortcut that starts the card, so a daily automation in Shortcuts can do it.
- Try this and report whether it works: a tap that also starts a fresh card in place of the old one, so the 8 hours begin again.
- Buttons need the iPhone to be unlocked with Face ID. Test this on a real iPhone.
- No spinning is promised on the card. It may be tried only after everything above works. Always On allows no animation.

## The wallpaper it sits on
Layout `five` ("Top five") in `web/index.src.html`, branch `next`: `lockTiles` and `homeTiles`. The covers end above the card on tall iPhones; the card covers only the lower part of the record.

## The spinning record: test this first
The Lock Screen wallpaper can be a Live Photo, which plays when the screen wakes. Save the Top five lock picture as a Live Photo in which only the record turns: about three seconds, whole turns, a gentle start and stop, first and last frame the same as the still picture. The covers never move. Some Live Photos made by apps are refused as wallpaper with "Motion not available", so prove it on a real iPhone before building on it. If it fails three times, keep the still picture and say why.

## Check on a real iPhone
The card stays clear of the covers with no notifications; one and two notifications; small and large text; light and dark; all five taps; what is left after the card ends.
No Spotify logo. Nothing goes to TestFlight unless the owner asks.
