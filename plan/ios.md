# iOS engineering view

December 27, 2026. Scope after the owner's later decisions: Spotify only, and shareable with friends.
"Confirmed" = a page or source file I read says so. "Inferred" = my engineering judgment or memory; test it before relying on it. Nothing here has been built or run on a phone.

## Decision
Build a fully native SwiftUI app with a widget extension. Keep the web app as it is, frozen, as a fallback.

| Route | For | Against | Verdict |
|---|---|---|---|
| Native SwiftUI | Best feel; app, widget and Shortcuts share one renderer | The wallpaper layouts must be redrawn in Swift | Do this |
| Native shell around the web app | Fastest first screen | Apple's guideline 4.2 wants more than "a repackaged website"; widget and Shortcuts cannot dependably draw through a web view in the background (inferred) | No |
| Web plus tiny widget app | Least new code | Two sign-ins, two looks, two things to maintain | No |

Port the 3 or 4 best layouts first, not all 11. Compare each with the web version side by side.

## Three findings that change the plan

1. **A sixth friend using their own Client ID inside our app appears to break Spotify's rules.** Policy VII.2 says one application may not use more than one Security Code, and defines that as the client ID ([policy](https://developer.spotify.com/policy.md), [terms VI.1.2](https://developer.spotify.com/personal/documentation/terms.md)). Neither page discusses users bringing their own ID, so this is a literal reading, not a ruling. Do not ship it without a written yes from Spotify.
2. **The smooth widget spin does not need a private API.** The best known sample does it with timer text and custom fonts. See below.
3. **Spotify sign-ins end after 180 days, whatever you do.** Refreshing does not extend them ([docs](https://developer.spotify.com/documentation/web-api/tutorials/refreshing-tokens)). The app and widget need a designed "Sign in again" state.

## Friends

### The Spotify list (confirmed)
- Owner plus five others. The owner does not count ([user management](https://developer.spotify.com/personal/documentation/web-api/concepts/user-management)).
- The owner needs Premium. The [tiers page](https://developer.spotify.com/personal/documentation/web-api/concepts/access-tiers) states no Premium requirement for the five; the user page says Premium still applies to playback control, which Setlist does not need.
- To add someone: Developer Dashboard, open the app, User Management, enter full name and the email on their Spotify account, Add user. A wrong email gives them a 403 error.
- An unlisted sixth person can still approve the app, but every data request then fails with 403. The app must turn that into a plain message, not "something went wrong".
- Removing someone frees the slot. It can take up to a couple of hours to take effect.
- Corrected in round 2: a developer may now hold up to 25 Client IDs, sharing one quota ([July 2026 post](https://developer.spotify.com/blog/2026-07-23-web-api-quota-updates)). The earlier limit of one is out of date. This does not make it acceptable to use several IDs for one app; see policy VII.2.
- Wider access is now the Business tier. The 250,000-user requirement was removed in December 2026, but it needs a registered business, verification and approval ([changelog](https://developer.spotify.com/business/documentation/web-api/references/changes/december-2026)). Not worth it for friends.

### Friend number six, best to worst
1. Swap a slot from someone who no longer uses it. Free and within the rules.
2. Let anyone open the app in sample mode, with no Spotify account data. Also needed for Apple's reviewer.
3. Ask Spotify whether a personal, non-commercial app may accept a user's own Client ID. If the answer is yes, build the flow below.
4. A separately owned copy with its own Client ID. Arguably a separate application, but every friend would carry upkeep. Not recommended.

Do not ask people to share a Spotify login, and do not register extra developer accounts to get more slots.

If Spotify agrees, the least painful flow is: hidden behind "Not on the list?"; check they have Premium; button opens Spotify's dashboard; the app shows the redirect address with a Copy button; friend creates an app, pastes that address and copies the Client ID back; Setlist validates its format and signs in immediately. Never ask for the client secret. Effort S to M, and support will fall on the owner.

### TestFlight
Confirmed ([TestFlight](https://developer.apple.com/testflight/), [overview](https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/)):

| | Internal | External |
|---|---|---|
| Who | Up to 100 members of the developer team, with a role | Up to 10,000, by email or public link |
| Review | None mentioned | First build is reviewed; later ones may not need a full review |
| Friend's effort | Accept a team invitation, then TestFlight | Install TestFlight, open the invitation |

Recommendation: owner internal, friends external by email. Friends should not be members of the owner's Apple developer team. Avoid the public link at first: it would let in people who then hit Spotify's 403.

Consequences:
- Builds stop after 90 days. Schedule a fresh build about every 60 days.
- Apple's reviewer will not be on the Spotify list. Provide a full sample mode and explain it in the review notes. Without this, a rejection is likely (inferred).
- Guideline 2.2 says TestFlight apps should be intended for public distribution and follow the review rules ([guidelines](https://developer.apple.com/app-store/review/guidelines/)). A permanent friends-only beta is a gray area; renewal is not guaranteed.

### First sign-in
- Client ID built in; never show the words "Client ID" to friends.
- Use ASWebAuthenticationSession with PKCE, no secret in the app.
- Spotify allows custom schemes for mobile apps, such as `my-app-login://callback`; the address must match exactly ([redirect rules](https://developer.spotify.com/documentation/web-api/concepts/redirect_uri)). Use a scheme unlikely to collide, for example `setlist-<random>://callback`. Add it beside the web address, so the web app keeps working.
- Ask once for all three permissions: `user-top-read`, `user-read-currently-playing`, `user-read-recently-played`. That avoids a second approval.
- Owner collects friends' Spotify emails before sending TestFlight invitations. Target for a friend: install, open, Continue with Spotify, Agree, done.
- Store tokens in a shared Keychain group. Spotify may replace a refresh token and kill the old one, so an app and widget refreshing together can sign the user out. One shared, locked refresh routine must handle this. Wipe tokens only on `invalid_grant`, never on network or server errors.

## The spinning widget

### How it works
I read the [WidgetAnimation sample](https://github.com/brycebostwick/WidgetAnimation).
- Its widget code uses `Text(date, style: .timer)`, custom fonts, masks and offsets. Those are public SwiftUI features.
- The system advances the timer text itself. Each font holds animation frames as digits. A second font blinks on and off, revealing layers a fraction of a second apart.
- The sample runs 16 layers at 8 frames a second. Its author claims 30 or more is possible.
- The repository also contains a compiled ClockHandRotationEffect framework that calls Apple's hidden `_clockHandRotationEffect`. The widget source does not call it and I found no reference in the project file. **Do not copy that framework.** It breaks guideline 2.5.1.

This settles the public-versus-private conflict in the earlier research: the font method is public, the clock-hand method is private.

### My design (inferred, to be proved)
- Keep the disc, sleeve and shading as one still image. Animate only a small label mark and the light on the grooves, as single-color glyphs.
- One turn every 10 seconds. The last timer digit repeats every 10 seconds, so the loop closes cleanly. A true 33 rpm turn at a low frame rate would jump about 12 degrees a frame at 15 fps; a 10-second turn moves about 2.4.
- 15 frames a second needs 30 layers. Try 8 and 15. Do not chase 30.
- The album cover sits still beside the record. Spotify forbids cropping, overlaying or animating artwork ([design rules](https://developer.spotify.com/documentation/design)). Those rules explicitly include widgets and also require the Spotify logo and attribution.
- Do not start or stop the spin with playback. Policy III.6 bars synchronizing recordings with visual media; decorative motion is safer, not guaranteed safe.

### What can break it
- An iOS change to timer text, custom fonts in widgets, or masks. No Apple promise covers this use.
- Large widgets with many layers may hit memory limits or stutter.
- It should freeze or slow in Always On and Low Power Mode, and must honor Reduce Motion.
- Tinted or clear Home Screen styles may recolor the widget, including the artwork.
- App Review: low private-API risk, but reviewers can still object that a feature is used outside its intended purpose, which 2.5.1 mentions.
- Battery: I found no measurements. Test over several days.

Every release must include a beautiful still version, switchable without rewriting the widget. It must look finished if motion stops.

## Keeping the widget fresh
Confirmed from [Apple's budget page](https://developer.apple.com/tutorials/data/documentation/widgetkit/keeping-a-widget-up-to-date.md): typically 40 to 70 refreshes a day for a frequently viewed widget. Exempt cases include app in foreground, an active audio session, being the Now Playing app, and the widget itself performing an app intent such as a button tap.

- **Shortcuts automation, "when Spotify opens or closes":** an App Intent can fetch the album and request a reload. Apple's exemption describes an intent performed by the widget, not one run by Shortcuts. Treat this as counting toward the budget. An old [developer report](https://developer.apple.com/forums/thread/658169) (iOS 14 era) found that reload requests from Siri Shortcuts were dropped after a few calls, for about five minutes.
- **Current bug:** in iOS 26.6, "App Is Closed" also fires when Control Center or Notification Center opens ([report](https://developer.apple.com/forums/thread/841128)). I found no fix confirmed. The intent must reload only when the album changed, and throttle itself.
- **Which album:** ask for currently playing first. If nothing is playing, use the latest item from recently played ([docs](https://developer.spotify.com/documentation/web-api/reference/get-recently-played)). Both remain available on the personal tier ([migration guide](https://developer.spotify.com/documentation/web-api/tutorials/february-2026-migration-guide)).
- **Limit:** opening or closing Spotify does not tell us when the next album starts. Never label the widget "Now playing". Show the album without a freshness claim.
- **Default without setup:** refresh every 30 minutes or so, on every app opening, and on a tap of a small refresh button. The automation is an optional extra.
- Never play silent audio to win the exemption. It misuses the feature, costs battery and invites rejection.
- No server in version 1. Push has its own limits, and it would mean holding friends' Spotify tokens.

## Other places
- **StandBy:** the best cheap extra. The small widget should be usable there (inferred). The in-app turntable, landscape and screen-on, will always look better than any widget.
- **Lock Screen widget:** one tiny, still record or album title. Single-color rendering suits text, not covers. S.
- **Control Center:** a "Refresh" or "Open turntable" control. S. Later.
- **Live Activity:** not in version 1. Apple ends it after 8 hours, it cannot use the network, the system ignores normal animation settings, and nothing animates on Always On ([Apple](https://developer.apple.com/tutorials/data/documentation/activitykit/displaying-live-data-with-live-activities.md)). Without a server it would show old music.

## Automatic wallpapers
Likely yes, after setup by hand. An [independent guide](https://calpaper.app/guides/shortcuts-wallpaper-automation/), updated October 27, 2026, reports steps checked on iOS 18.0, 26.5 and 27.0, built in a simulator. It is the maker of a wallpaper app, not Apple.

- Setlist supplies a "Make Wallpaper" action that returns an image. Apple's Set Wallpaper Photo action applies it. The guide used a Photos album; an image passed straight from our intent is inferred to work.
- The target must be an existing Photos-type Lock Screen. Color, Emoji, Weather and Photo Shuffle [fail](https://yearindots.com/photos-cannot-be-set-on-the-selected-wallpaper/).
- Turn off Show Preview and Crop to Subject. Run once by hand and choose Always Allow. On iOS 18 to 26 choose Run Immediately. In iOS 27 the trigger lives inside the shortcut.
- Neither source confirms a locked phone overnight. Test that specifically.
- iOS does not let an app install a personal automation silently (inferred), so write a picture-by-picture setup screen. Weekly is a better default than daily: top albums change slowly.
- Unresolved Spotify question: terms IV.3.1 forbid persistent copies beyond temporary caching, and II.4.3 bars offering artwork as a standalone product. Saved wallpapers already carry this risk on the web version. Prefer passing the image directly to Shortcuts over piling up files.

## Building without Xcode
- GitHub's `xcode-27` runner is generally available ([GitHub](https://github.blog/changelog/2026-10-16-xcode-27-runner-image-generally-available/)). Public repositories build free. A private free account gets $12 a month, and macOS costs $0.062 a minute ([billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)): about 190 minutes. A [published pipeline](https://dev.to/toddsullivan/shipping-to-testflight-without-fastlane-raw-xcodebuild-auto-incrementing-builds-and-one-neat-p2h) took 8 to 12 minutes a run, so roughly 16 to 24 runs a month.
- Use a private repository. Do cheap checks first and upload only from the main branch.
- Signing: GitHub's own guide exports a certificate from Xcode. To avoid that, use an App Store Connect API key with Apple's cloud signing and `-allowProvisioningUpdates` (from memory; this is a main thing the proof must establish). Cloud signing may need a high-privilege key.
- The owner creates that key and puts it straight into GitHub's Secrets screen. Never paste it into chat or a file.
- Generate the project file from a text description, for example with XcodeGen, so no one edits it in Xcode.
- Test on the runner: unit tests for sign-in and token handling, layout image comparisons, simulator screenshots at several phone sizes. Widget motion, battery, StandBy and automations can only be judged on a real iPhone.

## Staged plan
Do not start a stage until the previous gate passes.

**0. Proof (S to M).** One screen, one small and one medium widget, sample album, no Spotify. Build on GitHub, install through internal TestFlight. Widgets shown: still, 8 fps, 15 fps. Include a test App Intent that returns a wallpaper image.
Gate: installs without Xcode; spin looks good for three days; no obvious battery drain; wallpaper changes on a locked phone. If the spin fails, ship the still design. If signing fails, set it up once on the owner's MacBook.

**1. Personal version (M).** Sign-in, top albums, turntable, real widget, tap to refresh, expiry and 403 messages, sample mode.
Gate: one week of daily use with no surprise sign-outs.

**2. Friends (S to M).** First-run flow, one friend first, external review, then the rest.
Gate: the first friend finishes with no help.

**3. Wallpapers (M to L).** Best 3 or 4 layouts, save and share, Make Wallpaper action, optional setup guides for automation.

**4. Extras (S each).** Lock Screen, Control Center, remaining layouts. Server only if real use shows staleness matters.

**Upkeep.** New build about every 60 days, re-sign in to Spotify every 180 days, a check of the widget with every iOS beta, $99 a year.

## Ranked recommendations
1. Prove build, spin and wallpaper on the owner's phone first. S to M, low risk.
2. Fully native SwiftUI. L overall, medium risk.
3. Public-API timer-font spin with a finished still fallback. M, medium risk.
4. Five named friends by external TestFlight, with sample mode. S to M, medium risk.
5. Refresh in layers, no server: timeline, app open, tap, optional automation. S to M, low risk.

**The bet:** a still widget so good that the spin is a bonus.

## Not verified
Real-device frame rate and battery; how MD Vinyl does it; timer-font behavior on iOS 27; Shortcuts reload budget; locked-phone wallpaper changes; cloud signing with no Xcode; Spotify's view of user-supplied Client IDs. Most web pages were read through a summarizing tool, not raw.
