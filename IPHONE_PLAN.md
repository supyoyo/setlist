# Setlist for iPhone: the plan
> **ON HOLD since December 27, 2026.** The owner is choosing a simpler direction, see `plan/direction.md`. Do not start from this file; ask the owner first.

For Claude Code on the owner's Mac. Written December 27, 2026. This is the only plan to follow. `plan/` is background; where it disagrees, this file wins.

## Where things are
| What | Where |
|---|---|
| The iPhone app | branch `iphone-app`, folder `ios/`. Its state: `IPHONE_STATUS.md` there |
| This plan, and **CrateKit**, the tested Swift code for making crates | branch `next`, folder `iphone/` |
| The web app, which the owner uses daily | branch `main` is live. Do not change it from the Mac |

Bring CrateKit over once: `git checkout origin/next -- iphone`, then commit it on `iphone-app`. A second session works on the web app and pushes to `next` and `main`, never to `iphone-app`.

## The owner's decisions
- Spotify only, and no Spotify logo. Album covers stay on the wallpapers, whole and untouched. Nothing cringy.
- The spin test starts before the full iPhone app, and making crates (step 3) may run alongside it.
- The crate is the look: a wooden crate that never changes, one album lifted out of it, a background that follows the album. Home Screen: a collage of the same covers.
- TestFlight only when the owner asks. No outside testers, no App Store review. Up to five friends, later.
- The repository is public: no keys, emails, Client ID or personal details in it.
- If the same problem fails three times, skip it and write down why. Save to GitHub after every change.

## What an app cannot do
No app can set the wallpaper, and there is no way around that. So Setlist makes the pictures, Photo Shuffle shows them, and a shortcut swaps them. Live Activities end after 8 hours, so none is planned.

---

## Step 1. Find out why the widget crashes
"Critical process SetlistWidget crashed" in `HomeScreenTests`. The app and the four picture tests are fine. **Nobody has read the crash log yet. Read it before changing anything.**

1. Run `HomeScreenTests` on a simulator from the Mac. Then open the newest `SetlistWidget*.ips` in `~/Library/Logs/DiagnosticReports`. Or run the SetlistWidget scheme with the debugger attached.
2. Match it:

| In the log | Likely cause | First thing to try |
|---|---|---|
| `EXC_RESOURCE`, `jetsam`, `per-process-limit` | Too much memory. Version C stacks 30 timer layers, each with a mask | Leave C out |
| `_dispatch_assert_queue_fail`, `swift_task_checkIsolated`, "incorrect actor executor" | Code marked for the main actor is called on another thread. Look at the `@MainActor` widget configuration, the entry view closures and the `UIColor { traits in … }` closures | Take `@MainActor` off what WidgetKit calls; mark the color closures `@Sendable` |
| `CTFont`, `GSFont`, or a forced unwrap near a font | One of the 47 fonts does not load inside the widget | Register them in code, and draw the plain label if that fails |
| "archived timeline is too large", "image being too large" | A picture bigger than a widget may hold | Scale it to the size shown |
| `EXC_BREAKPOINT` in our own files | A forced unwrap or index of ours | Fix that line |
| Code signing, `CODESIGNING`, launch refused | The simulator build is unsigned | Sign locally: `CODE_SIGN_IDENTITY=-` |

3. If the log does not say, put only version A in the bundle. Then add D, B and C, one at a time, and run the test after each. The one that crashes is the fault. If it is C and three fixes fail, drop C and carry on.
4. Also open: the medium pictures of C show a label without print. Check whether it is empty for a moment, because that would flicker.

**Done when** all remaining versions stay on the simulated Home Screen for five minutes, the full GitHub run passes including "builds for a real iPhone", and `IPHONE_STATUS.md` says what the cause was.

## Step 2. The spin test on the real iPhone
The owner plugs in the iPhone and runs it from Xcode. Ask them to look at A to D for smoothness, on light and dark, after a restart, in Always On and in StandBy. Then the one-week test in `plan/design-round2.md`. Widgets are not made to animate, so a version may stop working in a later iOS. Say so.

**Decided by the owner on December 27, 2026:** step 3 may start during that week. Do not wait for the test to end.

## Step 3. Make crates in the app
CrateKit does the hard part, and its numbers and pictures match the web app.

1. `cd iphone/CrateKit && swift test`. On a Mac this also compiles what could not be compiled on Linux (`CoreGraphicsBrush.swift`, the CryptoKit part of `Spotify.swift`) and compares 26 pictures with the web app's. Fix the brush until they match; never raise a limit. Look at the pictures too: text upright, shadows falling down, no lines at the edges.
2. Add it to `ios/project.yml`: `packages: { CrateKit: { path: ../iphone/CrateKit } }`, and as a dependency of the app and the widget. Add Instrument Sans Medium and Bold (free license) to the app's fonts.
3. **Sign in** with `SpotifySignIn` and `ASWebAuthenticationSession`. The token goes in the Keychain, in a group the widget can read, readable after first unlock. The Client ID comes from a file that git ignores. The owner adds the app's address (such as `setlist-app://signed-in`) in their Spotify dashboard. Spotify's guide allows such addresses for apps, but some developers have had them refused. If that happens: use the web app's address, which is already allowed, and ask the web session to pass sign-ins that start with `ios.` on to the app.
4. **Storage** in an App Group folder: album lists, covers (640 px), one `CoverColor` per cover, the crate saved last, `Months`. Never throw away the last good crate because a request failed.
5. **One screen**: the Lock Screen and Home Screen as they will look, the crate to pick from, 6, 12 or 24 albums, and Save. Copy the web app's wording and order. No tab bar, no settings page until something needs one.
6. **Save** puts the pictures in the Photos album "Setlist" and takes the old ones out. Make all new pictures first, then swap. Touch nothing outside that album.

Memory: draw one full-size picture at a time, write it to disk, let it go. A 1320 by 2868 picture is about 15 MB while it is drawn, plus its shadows.

**Done when** the same albums give the same crate as the web app, side by side, on a small and a large iPhone, and airplane mode shows a clear message with the last crate still there.

## Step 4. A fresh crate every week, without a tap
An App Intent, **Make a new crate**: gets the albums, draws the pictures and returns them as files (`some IntentResult & ReturnsValue<[IntentFile]>`), with 6, 12 or 24 as a choice, 12 by default. The owner already has a working shortcut, Save to Setlist, that empties the album and fills it again. The automation is: Time of Day, weekly, Run Immediately, Make a new crate, then the same steps.

Find out on the real iPhone, and report plainly:
- Does Delete Photos wait for a tap when the iPhone is locked? If so, let the app swap the album itself, as in step 3.6.
- Is there time and memory for 12 pictures inside an intent? If not, draw them in a background task the night before and hand them over.
- Does Photo Shuffle notice the new pictures by itself, and how soon? Everything depends on this. If it does not, a weekly notice that opens the right place is the honest answer.
- When Spotify wants a new sign-in: keep last week's crate, show one notice, never empty the album.

## Step 5. The Home Screen widget: tap a cover, hear the album
A widget with the crate's covers. Tapping one opens that album in Spotify through its `https://open.spotify.com/album/…` link. Small: today's album. Medium and large: a whole-cover collage from `Layout.collage`, 4 to 12 covers. Let the winner of the spin test be the small one.

## Step 6. Small things worth trying, in this order
1. **Pick a record** as a Lock Screen control (iOS 18): opens the app on the crate, ready to flick through.
2. **The record that turns when the screen wakes**: the crate picture as a Live Photo where only the visible part of the record moves, three seconds, first and last frame the same as the still. Some Live Photos made by apps are refused with "Motion not available", so prove one on the real iPhone first. It is unknown whether Photo Shuffle plays them.
3. **StandBy**: the small widget at night size, record large, no background.

## Not planned
A Live Activity card (ends after 8 hours; see `plan/old/IPHONE_CARD.md`), a watch app, other music services, accounts, any server of ours.

## Every time, before saying it works
All tests after the last change. Real screenshots, looked at: small and large iPhone, light and dark, tinted Home Screen, large text, VoiceOver labels. No warnings. Then `IPHONE_STATUS.md`: what works, what is broken, what was not tried on a real iPhone.

---

## The prompt to paste into Claude Code
```
Read IPHONE_PLAN.md on the next branch of supyoyo/setlist (git show origin/next:IPHONE_PLAN.md) and follow it from the first step that isn't done. IPHONE_STATUS.md on iphone-app says where things stand.

Start with step 1: read the crash log before changing anything, and tell me in one sentence what it says. When the widget stays up, go on to step 2 and tell me when to plug in my iPhone. While the one-week spin test runs, go on with step 3.

Work hands-off and make reasonable choices. Only stop to ask if something costs money, can't be undone, or needs my login. Work only on the iphone-app branch and save to GitHub after every change. Don't send anything to TestFlight unless I ask. Never loosen a test to make it pass. If the same problem fails three times, skip it and note why.

Keep messages short. End with what's done, what I should check on my phone, and what needs my OK.
```
