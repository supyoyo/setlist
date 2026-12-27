# Skeptic: is a server worth it, and what will annoy the owner in month three?

December 26, 2026. Scope: Spotify only, shared with friends by TestFlight.
**Confirmed** = I read it on the linked page (several were stored copies, read through a summarizer). **Inferred** = my reasoning. **Memory** = not checked today. Effort: S = a day or less, M = several days, L = weeks.

## Verdict
**No server now, and none for this app later unless Spotify and Apple both change their rules.** Friends make the case weaker. A server would only speed up "now playing", Apple can still delay or drop the update, and the owner would be guarding up to six people's Spotify sign-ins.

The cheaper way past the refresh limit is to stop needing refreshes: one refresh can carry hours of pre-planned pictures.

## 1. What a server would improve

| Feature | Does a server help? | Why (inferred unless linked) |
|---|---|---|
| Top albums widget | No | Rankings move slowly; one fetch a day is plenty |
| Rotating through favorite albums | No | The phone can plan this alone (below) |
| Wallpapers | No | Made when the app is open |
| Turntable in the open app | No | The app can ask Spotify directly |
| Spin | No | Drawing trick; no data involved |
| "Now playing" with the app closed | Somewhat | The only real benefit |

### Apple's limits remove most of that benefit
- Confirmed: widget pushes are [budgeted and delivered opportunistically](https://developer.apple.com/documentation/widgetkit/updating-widgets-with-widgetkit-push-notifications.md), as an addition to normal refreshes and not a replacement.
- Confirmed: a push only makes the widget reload its timeline. It carries no guarantee of when.
- One developer's report, with no Apple reply: some pushes are [accepted by Apple but the widget never reloads](https://developer.apple.com/forums/thread/839182), or the picture stays stale until the app is opened.
- Inferred: Spotify's Web API will not tell our server when a song changes, so the server must keep asking.

### What the phone can do without one
Confirmed, from [Apple's widget guide](https://developer.apple.com/documentation/widgetkit/keeping-a-widget-up-to-date.md): a frequently viewed widget typically gets 40 to 70 refreshes a day; each widget has its own budget; button taps and an open app do not count; one refresh can supply many future entries, about 5 minutes apart or more.

So one refresh could load 24 entries at 15-minute spacing: 6 hours of changing albums, about 4 refreshes a day. That is well inside the budget. A tap for "next album" is also free.

The app's own "active audio" and "Now Playing app" exemptions do not help: Spotify is playing the music, not Setlist (inferred). Playing silent audio to qualify would be a bad idea: battery drain, review risk, and it could interrupt Spotify.

## 2. Cost and upkeep
- Money: $0 to $5 a month. Cloudflare's free plan gives [100,000 requests a day, 5 timed jobs and 10 ms of processor time per run](https://developers.cloudflare.com/workers/platform/limits/index.md). The [paid plan starts at $5 a month](https://developers.cloudflare.com/workers/platform/pricing/index.md).
- Setup: L for a non-developer (judgment): sign-in storage, polling, push tokens, an Apple key, deletion, alerts.
- Upkeep: perhaps an hour or two in a quiet month, and an unplanned evening when something fails (judgment). Nobody else is on call.

### Can a free serverless plan really send Apple pushes?
**Probably yes. This is not the reason to say no.**
- Confirmed: Apple requires [HTTP/2 and TLS 1.2 or later](https://developer.apple.com/documentation/usernotifications/sending-notification-requests-to-apns.md).
- Confirmed: the signing method is [ES256, with the token renewed every 20 to 60 minutes](https://developer.apple.com/documentation/usernotifications/establishing-a-token-based-connection-to-apns.md). A serverless job must therefore save and reuse its token.
- Measured here: one such signature took about 0.05 ms of processor time in Node on this machine, not on Cloudflare. Waiting on the network does not count toward Cloudflare's 10 ms. Processor time should fit for six people.
- A [published package](https://unpkg.com/@fivesheepco/cloudflare-apns2@13.0.0/README.md) says it sends Apple pushes from Cloudflare Workers. I found no Cloudflare page promising HTTP/2 to Apple's servers and did not send a test push. Prove that before building on it.

## 3. How friends change the answer
**They make it a firmer no.**
- Without a server, each friend's sign-in stays in the Keychain on their own phone. With one, the owner holds everybody's.
- Confirmed: Spotify says to treat a [refresh token like a password](https://developer.spotify.com/personal/documentation/web-api/concepts/refresh-tokens.md).
- Confirmed: its [policy](https://developer.spotify.com/policy) requires a privacy policy, industry-standard security, an easy disconnect, and deletion of personal data within 5 days of disconnecting. Parts of this apply without a server too; a server makes them much harder to meet.
- Inferred: a leak at today's scope exposes top artists and tracks. Adding "now playing" also exposes what friends are listening to, and when.
- Confirmed: Spotify [counts quota per developer account](https://developer.spotify.com/blog/2026-07-23-web-api-quota-updates), not per app; [the amounts are not published](https://community.spotify.com/t5/Spotify-for-Developers/Web-API-quota-updates-for-Development-Mode/td-p/7508852).
- Arithmetic: six people checked every minute is 8,640 requests a day. Six widgets refreshing 70 times each is 420. The server would use about 20 times more of one shared, unknown allowance.
- Inferred: when Spotify issues a replacement token the old one stops working. If server, app and widget all renew separately, they can sign each other out.

### What breaks for everyone at once
1. **The TestFlight build passes 90 days.** Same day for all.
2. **The owner's Premium lapses.** The app is allowed only while its owner has Premium; assume it stops for all.
3. **Spotify changes a rule or endpoint.** It did in February, June and July 2026.
4. **An iOS update breaks the spin.** Staggered, as friends update.
5. **The shared Spotify quota runs out.**
6. **The $99 membership lapses.** Assume TestFlight stops (memory).
7. **Someone deletes or replaces the Spotify app registration.** Everyone signs in again.

Spotify's 180 days run separately for each person, but friends who join on the same weekend will expire together.

### Support load (judgment)
Expect the first week to be the peak: adding each Spotify email, the TestFlight install, a wrong account, finding the widget. After that, mostly "it says sign in again". Reduce it with one invitation message, a plain error for "this Spotify account isn't on the guest list", and a small screen showing version, last refresh and sign-in date.

## 4. Spotify beyond the cap, precisely
- **Personal tier.** Confirmed on the current [access tiers page](https://developer.spotify.com/personal/documentation/web-api/concepts/access-tiers): the owner plus up to five other people added in User Management. So **six people in all**. Corrected in round 2: Spotify's [user management page](https://developer.spotify.com/personal/documentation/web-api/concepts/user-management) says the owner does not count.
- **Premium.** The owner needs it. The tiers page states no such rule for the other five. Have one friend on a free account test it.
- **Sixth friend.** Only listed people can use the app. A place must be freed, or that friend waits. I did not confirm the exact error.
- **More than that.** [Business access](https://developer.spotify.com/business/documentation/web-api/concepts/access-tiers) needs a registered business, business verification and approval of the integration. Nothing in between was visible.
- **The 250,000 figure.** Corrected in round 2: this requirement was [removed in December 2026](https://developer.spotify.com/business/documentation/web-api/references/changes/december-2026).
- **Realistic for this owner? No.** Personal is for non-commercial projects, and forming a company for a friends' app buys an application, not an approval.
- **Several registrations.** An account may now hold 25 Client IDs, but quota is shared. Using them to seat more friends looks like dodging the cap. I would not risk the account.
- **Friend registers their own app.** Corrected in round 2: [policy VII.2](https://developer.spotify.com/personal/documentation/policy) allows one Client ID per app, so do not build this without Spotify's written agreement.

**Plan for five named friends.** That is the product, not a stepping stone.

## 5. Simpler alternatives

| Option | Verdict |
|---|---|
| Widget fetches for itself, with a planned timeline | **Do this.** No server, no shared secrets |
| "Next" button on the widget | **Do this.** Exempt from the budget |
| Shortcuts automation: refresh when Spotify opens or closes | Optional, for the owner. Memory: iOS has app-open and app-close triggers. Whether this reliably refreshes a widget needs a phone test. Too fiddly to ask of friends |
| iCloud | Skip. It syncs data between devices but does not know when a song changes |
| Scheduled GitHub job for "now playing" | No. Runs can be [late or dropped, and stop after 60 quiet days in a public repository](https://hackernoon.com/your-github-actions-cron-job-can-disappear-without-failing). It would also hold friends' sign-ins |
| Automated build job for TestFlight | Worth it. This is the real use for GitHub. [Standard runners are free for public repositories](https://docs.github.com/en/actions/reference/usage-limits-billing-and-administration). Private ones use an allowance. Keep signing keys in encrypted secrets, never in files |

### Would a server be useful for other apps?
Only for an app whose central job needs it: shared data between people, a secret key that can't ship in an app, or work while every phone is asleep. Do not buy one ahead of the need. When one appears, a small function for that app is a day-one task then too. What does carry over is the build pipeline, sign-in code, Keychain storage and widget code.

## 6. Stress test of the native plan

| When | What annoys | Fix |
|---|---|---|
| Before friends join | [First external build goes to Apple review](https://developer.apple.com/help/app-store-connect/test-a-beta-version/overview-of-testflight/). Inferred: Apple's reviewer is not on the Spotify guest list and can't sign in | A demo mode with sample covers made for it. It also gives friends something to see before sign-in |
| Day 90 | Build expires; app stops for all | New build every 60 days, by automated job plus a calendar reminder. Show "update by" in the app |
| Day 180 | [Sign-in expires; renewing does not extend it](https://developer.spotify.com/blog/2026-06-18-refresh-token-expiration) | Save the sign-in date. Ask at about day 165, in the app. Widget keeps the last picture and never goes blank |
| Any iOS update | Spin stops or draws wrongly | Still record as the normal design; spin behind a switch |
| Any time | Spotify changes the API | Keep a saved copy of the last good result; one file holds all Spotify calls |
| Each new permission | Everyone approves again | Decide permissions before the first friend signs in |

**The spin.** Hackaday explains the [smooth method and warns it may not last](https://hackaday.com/2025/05/17/animated-widgets-on-apple-devices-via-a-neat-backdoor). The [sample project](https://github.com/brycebostwick/WidgetAnimation) says it uses public APIs at 8 frames a second. I found no evidence on current iOS either way. Give it a fixed two-day trial on the owner's phone. The widget must look finished when still.

**Artwork risk.** Spotify's [policy](https://developer.spotify.com/policy) also says cover art must not be offered as a standalone service and must link back. An app whose main output is cover-art wallpapers sits close to that line (inferred). Small and private lowers the exposure; it does not make it compliant. Another reason not to chase the App Store or Business tier.

### Not worth doing
- Server, accounts, or analytics
- Real-time "now playing" in the widget. Inside the open app, fine
- App Store release or Business application
- Live Activity, iPad, Watch and Mac versions in the first release
- Porting all 11 wallpaper layouts at once. Port the 3 or 4 the owner really uses; the web app keeps the rest
- Silent audio or multiple registrations to get around limits

## 7. Ranked recommendations
1. **No server; planned timeline plus a "next" button.** Changes all day within Apple's rules. Effort M, risk low.
2. **Automated TestFlight builds every 60 days.** Prevents the one failure that is certain and hits everyone. Effort M, risk medium (signing setup).
3. **Expired sign-in and offline handled gracefully.** Last picture stays; one tap to sign in. Effort S, risk low.
4. **Design for five named friends, with demo mode and a one-message invitation.** Effort M, risk low to medium (Apple review).
5. **Beautiful still record first; spin as a two-day trial behind a switch.** Effort S for the trial, risk high for the spin, low for the app.

## The one bet
A gorgeous still vinyl widget that changes through the day and never shows an error. Friends will forgive a record that does not turn. They will delete a widget that goes blank.

## What would change my mind
Apple guaranteeing prompt widget pushes and Spotify offering song-change notifications and wider access for individuals. All three, not one.

## Still to test on a real phone
A free-account friend signing in; spin on the current iOS; widget refreshing its own Spotify sign-in without conflicting with the app.
