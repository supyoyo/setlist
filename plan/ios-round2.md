# iOS engineer, round 2

"Confirmed" = read at the linked source. "Inferred" = engineering judgment, still to be tried on a phone. Four sources checked this round.

**Correction to my round 1:** I said one Client ID per developer. That is out of date: [up to 25 since July 2026, sharing one quota](https://developer.spotify.com/blog/2026-07-23-web-api-quota-updates). The skeptic was right. The rule against more than one ID for the same app still stands (VII.2).

## Feasibility challenges

### Matched Set seams (design)
The 5% lighter card is the right answer to a color seam. Four other seams remain:

1. **Dark mode.** Design gives the widget light and dark versions, but a saved wallpaper does not switch with it. At night a dark card would sit on a pale wallpaper. Fix: "Match my wallpaper" keeps the wallpaper's color in both modes.
2. **Tinted and Clear.** iOS removes the widget's background, so no color match is possible. Accept a glass version and do not promise a match.
3. **Two pictures, two jobs.** Lock and Home need different images. The person must set the Lock picture, then change the Home picture separately, and avoid iOS blur, zoom or crop. "Three steps in 25 seconds" looks optimistic (inferred). Time it with one friend.
4. **"In the sleeve, then out" is an idea, not an animation.** iOS controls the unlock transition. The two pictures can suggest it; the record will not visibly slide. The app's text must not imply it does.

Also, "last played" and "match my wallpaper" conflict: the first changes daily, the second should not. They must be separate choices.

### Light through the day (design)
Feasible, with changes.
- 48 entries over 16 hours is one every 20 minutes, above Apple's [suggested 5-minute minimum](https://developer.apple.com/tutorials/data/documentation/widgetkit/keeping-a-widget-up-to-date.md). Exact delivery times are not promised.
- Every entry stores a drawn view, so 48 with cover art may strain widget memory (inferred). Start with 12, reuse one small cover, and draw the light as shapes.
- Calculate the light from the clock, never from "steps since refresh". Otherwise a reload makes it jump.
- iOS animates changed widget views by default. Turn that off for the cover, whose animation Spotify forbids.
- 12 entries combined with 30 spin layers multiplies the work. Test the spin alone first; add light only if both hold up.

It is a fine detail, but few people will notice it. It is not a reason to delay the spin.

### Spin on tap (product and design)
This is the safest motion available, and the documented one.
- Confirmed: widgets support built-in SwiftUI animations, [up to two seconds](https://developer.apple.com/tutorials/data/documentation/widgetkit/animating-data-updates-in-widgets-and-live-activities.md), and none on Always On.
- Confirmed: a button tap [always guarantees a timeline reload](https://developer.apple.com/tutorials/data/documentation/widgetkit/adding-interactivity-to-widgets-and-live-activities.md). Buttons do nothing on a locked phone until it is unlocked.
- Implementation: the tap adds one to a saved turn count; the record's angle animates by 360 degrees over about 1.8 seconds. A full turn should work because the number changes, but this needs a phone test.
- No network call in the tap. Use preloaded albums, or it will feel slow.
- **Design's sequence is too intricate.** Tuck in, swap the cover while hidden, slide out, turn: a widget moves between two saved states and does not run a multi-step script. Simple version: cover cuts instantly, new record slides out with one turn. Prototype the tuck only if that already looks right.

## 1. The spin
**Vote: yes, proof first, and the spinning record is the main thing being proved.** A one-week trial, not two days (skeptic) and not deferred to stage 4 (product). The owner asked for it, so learn the answer before designing around it.

Install four widgets side by side: continuous 8 fps, continuous 15 fps, turn on tap, still. The record needs a visible off-center label mark and uneven light, or rotation will not show. One turn takes about 10 seconds, so movement between frames is small.

**Keep continuous spin only if all are true:**
- The owner, seeing it unprompted for a week, still wants it on.
- No visible jump at the loop, and no blank or frozen widget in normal use, over seven days.
- It recovers after restart, app update, Low Power Mode and overnight.
- Compared with a still-widget day of similar use, no obvious battery loss. Attribution is rough; treat about 3 percentage points or more as a warning and repeat the test.
- It uses no private API.

**Result:** pass, and continuous spin is on by default for the owner, with a Motion switch. Fail, and turn on tap becomes the default. Drop to still only if both fail. Every release keeps the still version ready. Retest on each iOS beta.

## 2. Wallpapers and policy
**Vote: keep them as a secondary, user-made export. Lower the risk; do not claim compliance.**

Confirmed in the [policy effective January 7, 2027](https://developer.spotify.com/personal/documentation/policy): no cover art as a standalone product (II.4.3); no analysis creating derived listenership metrics (III.13); artwork must be attributed and linked. It does not mention wallpapers.

Least risky design:
- **Default Matched Set has no artwork in either picture:** album-colored paper, a plain sleeve and record. The widget shows the real cover, with attribution and a working link. That keeps the look while the artwork stays where its rules can be met.
- **Cover version of the Lock Screen is an explicit choice**, with a small title, artist and Spotify credit.
- **Saving:** use the iPhone share sheet or hand the image to Shortcuts. The app keeps no library of finished pictures. A saved cover may still conflict with the storage terms.
- **Sharing:** send the Spotify album link and the look settings. The artwork-free picture may go too. I would not build a button that sends cover pictures, as design proposes.
- **Top albums:** call them "Albums from your top songs". No scores, counts or percentages; work it out on the phone and discard the working. This may still fall under III.13.

Ask Spotify one written question covering saved covers, albums derived from top tracks, and user-supplied Client IDs.

**Change in the web app now:**
- Replace "The more you play it, the bigger it gets." and "Most played". Spotify supplies a ranking, not play counts. Use "Albums from your top songs" and "Your order".
- Change "Open in Spotify" to an approved phrase such as "Open Spotify".
- Show the Spotify logo and an album link beside displayed covers.
- Add a short privacy page. The build has a "Disconnect Spotify" button and one line on what it reads, but the word "privacy" appears nowhere. I did not test what disconnect deletes.
- Do not add more collage layouts.

## 3. Matched Set
**Vote: main wallpaper screen, but not the main screen of version 1.** The app opens on the widget's album and turntable. Matched Set follows as stage 3. Making it first would put the riskiest content and most awkward setup ahead of what the owner requested.

Matched Set has one fixed composition, so it needs no layout picker. The cut to five applies to separate cover wallpapers:

**Sleeve, Ranked, Grid, Shelf, Poster.** Same as design's list. Sleeve replaces Record; these five look most different from each other. Drop Scatter first because it tilts artwork. Keep covers fully visible and away from clock and bottom buttons. The web app keeps the rest for now.

## 4. Last played and the widget
**Vote: "Last played" is right, with no time or "now" on the widget.**

| Time since last successful check | Widget shows |
|---|---|
| One hour | Same album, no message |
| One day | Same album. If newer listening could be read, it has changed |
| One week offline or signed out | Same album, plus a small "Open Setlist" line. Never blank |

If the person simply has not listened for a week, keep the album with no message. Staleness means "could not check", not "did not play".

- **Default:** last played. Second choice: "My albums", with a next control. Third, later: "Match my wallpaper".
- **Next:** tapping the record moves on through up to 12 preloaded recent albums with one turn. A visible small arrow is needed until testing shows people find the hidden tap. Tapping the cover opens the turntable.
- After browsing, return to last played at the next normal refresh, not within seconds.
- Resize covers on the phone. Keep this cache small and temporary; clear it on disconnect.

## 5. Friends
**Vote: five named friends by external TestFlight email.**

1. Owner asks: "What name and email are on your Spotify account?"
2. Spotify dashboard, open Setlist, User Management, add that name and email exactly.
3. App Store Connect, TestFlight, friends' group: add the email they use for Apple TestFlight. It may differ from the Spotify email.
4. Send: "You're in. Install TestFlight, open the invitation, install Setlist, tap Continue with Spotify."
5. Do the first friend together, then invite the others one at a time.

Before anyone joins, fix the permission list and pass Apple's first external review with sample mode.

**Sixth friend, told before installing:** "Spotify limits this app to five friends, and all five places are taken. I can add you if one opens up." In the app, for anyone unlisted: "Setlist can't use this Spotify account yet. Ask the person who invited you to add it." Sample mode still works. No own-Client-ID route unless Spotify agrees in writing.

## 6. Version 1 and order

| Stage | Owner holds | Owner personally does |
|---|---|---|
| 0. Proof | Real app icon and four sample widgets on the phone | Finish Apple enrollment, connect a private GitHub repository, create the Apple key and enter it in GitHub Secrets, install TestFlight, judge for a week |
| 1. Mine | Own last-played album, chosen spin, turntable, sign-in | Add the app's return address in Spotify, sign in, use it for two weeks |
| 2. Friends | First friend's phone working, then four more | Collect emails, add people, submit for Apple review |
| 3. Matched Set | Matching Lock, Home and widget | Set it once and report where setup is awkward |
| 4. Extras | Cover layouts, automatic wallpaper trial, Lock Screen widget | Choose which are worth keeping |

**Version 1 is stages 0 to 2.** The web app continues to provide wallpapers until stage 3.

**I would drop from my first proposal:** the wallpaper action in the first proof. It tests a later feature and muddies the spin decision. The Shortcuts refresh automation also moves to extras.

**Strongest objection:** design's Matched Set as the whole app. It relies on people correctly setting two pictures, looks mismatched in several iOS modes, and puts artwork export at the center. The idea is excellent as chapter two.

**The bet, revised:** prove the owner's spinning record in week one. Turn on tap is the dependable version if continuous spin fails.
