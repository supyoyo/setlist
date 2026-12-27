# Product view: what Setlist should be

December 26, 2026. Scope: Spotify only, for the owner and friends, by TestFlight. "Confirmed" means the linked page says it (pages were read through a summarizing tool, not word for word). "Inferred" means my judgment.

## The core
**The album you last played, sitting beautifully on your phone.**

A Home Screen widget shows the last album you played: whole cover, record tucked behind it. Wallpapers become the second feature, something you change every month or so. The turntable is where a tap on the widget leads.

Why "last played" and not "now playing": it is still true an hour later. A "now playing" widget that lags is wrong; a "last played" one is merely older. That removes most of the refresh-limit problem without a server.

## What the market shows

| App | Confirmed | Lesson |
|---|---|---|
| [MD Vinyl](https://apps.apple.com/us/app/-/id1606306441) | 4.6 from 31K ratings; still adding vinyl styles, tilt and shake effects | The look sells. Do not compete on number of skins |
| [MD Vinyl reviews on a third-party site](https://worldsapps.com/sv/reviews-md-vinyl-music-player) | 17 reviews shown; most common complaint (4) is a widget that does not update by itself or needs a tap; 2 say Spotify users get less | Honest freshness and first-class Spotify are the openings. Small, secondhand sample |
| [Product Hunt comments](https://www.producthunt.com/products/md-vinyl-2) | Praise for looks; some find the realistic style hard to use | Keep controls plain |
| [Airbuds](https://apps.apple.com/us/app/airbuds-widget/id1638906106) | 4.8 from about 165K ratings; friends' listening in a widget. Complaints: miscounted plays, delays, recaps that do not match | Friends bring people back; wrong numbers lose trust |
| [stats.fm](https://apps.apple.com/app/1526912392) | 4.6 from about 48K; complaints about clutter and totals that disagree | Do not become a statistics app |
| [Muwi](https://apps.apple.com/us/app/id1637805242?l=en-us) | 4.1 from 190; paid status that does not stick | Never add purchases here |
| [Opus](https://apps.apple.com/app/id6745432548) | Daily wallpaper through Shortcuts, but no direct Spotify; only 5 ratings | Automatic wallpaper for Spotify listeners is thinly served |
| [WallShift](https://apps.apple.com/us/app/wallshift-wallpaper-schedule/id1606618197) | 2.7 from 6 ratings; reports of iOS updates breaking it | Automatic wallpaper is fragile, so keep it optional |

What I did not see done well (inferred, not a full survey): treating the cover with respect, being honest about how fresh the widget is, and doing both for Spotify with no ads, upsells or feed.

## Spotify facts that shape the product
Confirmed:
- [The owner does not count](https://developer.spotify.com/personal/documentation/web-api/concepts/user-management). It is you plus 5 friends, 6 people in all. You type each friend's full name and exact Spotify email into the dashboard; a mismatch gives an error (403). Removing someone frees the slot.
- [You need Premium](https://developer.spotify.com/personal/documentation/web-api/concepts/access-tiers). Friends need it only for [playback control](https://developer.spotify.com/personal/documentation/web-api/concepts/user-management), as far as the page says. Avoiding playback control should therefore let free-account friends in (inferred; test with one).
- [Sign-in lasts 180 days](https://developer.spotify.com/personal/documentation/web-api/concepts/refresh-tokens), then each person must approve again. The token can also be replaced on refresh, so app and widget must not both refresh it separately.
- [Request limits are shared and unpublished](https://developer.spotify.com/personal/documentation/web-api/concepts/rate-limits-personal), across all your personal apps. Cache, and do not poll.
- [Wider access](https://developer.spotify.com/documentation/web-api/references/changes/december-2026) no longer needs 250,000 users, but needs a registered business, verification and approval.
- [Recently played](https://developer.spotify.com/documentation/web-api/reference/get-recently-played) needs one new permission, returns up to 50 tracks, and excludes podcasts.
- [Top items](https://developer.spotify.com/documentation/web-api/reference/get-users-top-artists-and-tracks) are a ranking by affinity, with no play counts. "The more you play it, the bigger it gets" overstates this; "Your favorites, biggest first" is safer.

**Policy risk the plan has not faced.** [The policy, effective January 7, 2027](https://developer.spotify.com/personal/documentation/policy):
- bars offering cover art as a standalone product. A saved wallpaper has no link or logo, so it plausibly falls foul of this (inferred). A widget linking to the album is a better fit.
- bars analyzing Spotify content, including derived listening metrics and user profiles. Taste matches, leaderboards and home-made recaps plausibly fall under this.
- bars games, including trivia, and syncing recordings with visual media.
- requires a privacy policy, an easy disconnect, and deletion within five days of it.

This is not legal advice. Small and private lowers exposure but does not make it compliant. It is another reason to stay on TestFlight and not go to the App Store. Never put the only copy of anything you value behind Spotify access.

## Friends, without a server
Make it "something I made that you can have", not a social network.
1. **Send an album.** From the widget's album, open the normal share sheet with its Spotify link and a line of text. The friend needs no slot and no app.
2. **Send a look.** Share layout and color settings as a link; the friend's Setlist applies them to their own albums. No listening data leaves the phone. My favorite: personal, private and cheap.
3. **Send a wallpaper.** Your finished picture through the share sheet, only when you choose to. Note the policy risk above.

Not possible without a server: live "what friends are playing". Do not build it. It needs stored listening data, consent and upkeep, and Airbuds already does it.

### The five places
- Choose five people who will use it. Ask for full name and Spotify email in the same message as the TestFlight invitation.
- Friend's path: accept TestFlight, open, Connect Spotify, approve, add the widget. Target: under two minutes.
- On a 403, say "Ask [owner] to add your Spotify email", not "Something went wrong".
- Sixth friend: swap someone out, or use Setlist with covers from Photos if the existing own-pictures mode is carried over. They can also receive albums and looks.
- Do not have each friend register a developer app: each needs Premium and a technical setup. Do not make extra apps to dodge the limit; the policy says quotas exist to keep use as intended, and I found no permission for it.
- Do not apply for Business just for friends.

### TestFlight
[Builds stop after 90 days](https://developer.apple.com/help/app-store-connect/test-a-beta-version/overview-of-testflight/). Friends' apps die unless a new build goes out, so plan one about every 75 days. That is the real upkeep cost. Friends should be external testers: the first build needs Apple's review, later ones may not need a full one. Internal testers skip that but need a role in your Apple account; avoid it for friends.

## Daily use or novelty

| Feature | Honest frequency | Verdict |
|---|---|---|
| Last-played widget | Seen many times a day | Core |
| Tap widget: turntable, then Open Spotify | Few times a week | Keep, one screen |
| Desk mode with screen on | Weekly for some | Keep, already designed |
| Wallpaper | Monthly | Keep, fewer choices |
| Monthly nudge: "Your albums changed" | Monthly | Later, off by default |
| Automatic wallpaper by Shortcuts | Daily if it holds | Experiment for owner only |
| Send a look | Occasional | Keep, second release |
| Smooth spinning | Delight for a week, then background | After reliability |
| Recaps, streaks, scores | Novelty, policy trouble | Cut |

## Disagreement with the plan
The spinning widget should not be the first milestone. The brief says there is no official continuous animation. The proven complaint about this category is staleness, not stillness. First ship a still widget good enough to keep if it never moves. Then try a short turn when tapped or when the album changes; I believe iOS 17 widgets can animate briefly between states, but have not checked. Test the continuous trick only in a side build, and only the record may move, never the cover.

A turning record is not automatically safe under the "syncing" rule. Do not tie its movement to the music.

## Cut
- 11 layouts down to 5 in the native app: Ranked, Spotlight, Grid, Wall and the vinyl one. Let the owner overrule after living with them. The web app keeps all 11.
- Surprise, if the five defaults are good. Keep Undo.
- Most color choices: Auto, Dark, Light, Custom.
- Lyrics, chat, feeds, playback controls, skins, ads, purchases, Live Activity, server.

## Order
0. **This week, no Xcode.** Add two friends to the existing web app. Learn whether free accounts work and where setup confuses them. Ask after two weeks who still has the wallpaper on.
1. **First TestFlight.** Sign-in, still last-played widget in small and medium, turntable, disconnect, clear errors, quiet "Updated 2:10 PM" inside the app rather than on the widget. Owner only for two weeks.
2. **Friends.** Add five, one at a time. Send an album, send a look.
3. **Wallpapers** in the native app, five layouts. The web app covers this until then.
4. **Motion.** Brief turn; keep only if it survives an iOS update and battery is normal.
5. **Maybe.** Automatic wallpaper, monthly nudge.

Move on from step 1 only when: the widget was right on 9 of 10 checks (right means the album played within about the last hour of listening), no blank widget for 14 days, and no unexplained sign-out.

If fewer than three of the five friends still have the widget after a month, stop adding features and keep it as a personal app. That is a fine result.

## Server
No. "Last played" removes the main reason for one. Reconsider only if, after a month of real use, staleness is still the top complaint.

## Not checked
Brief widget animation on iOS 17 and later; whether free-account friends work in practice; Shortcuts wallpaper on current iOS (one search, with several reports of wallpaper bugs on iOS 26, none opened); real App Store review text for MD Vinyl, which its page did not show. Used 11 web searches, plus page reads.
