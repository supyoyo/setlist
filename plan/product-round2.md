# Product, round 2

"Confirmed" = a page or our own code says it (pages read through a summarizing tool). Everything else is judgment.

## Corrections first
- **Client IDs.** iOS says one per developer. Out of date: [Spotify's July 23 post](https://developer.spotify.com/blog/2026-07-23-web-api-quota-updates) raised it to 25, with one shared quota. It gives no permission to use extra ones for more friends, so the advice stays: don't.
- **Six people.** Skeptic left this open. [User Management](https://developer.spotify.com/personal/documentation/web-api/concepts/user-management) says the owner does not count toward the five.
- **250,000 users.** Skeptic was unsure. The [December changelog](https://developer.spotify.com/documentation/web-api/references/changes/december-2026) says it was removed; a registered business is still needed.
- **Mine.** In round 1 I put motion last. That was wrong for an owner who asked for it by name.

## 1. The spin
**Vote: yes, one week, first.** It is the owner's request and the biggest unknown.

Build three versions on the owner's phone: 8 frames a second, 15 frames a second, and **one turn on touch**. The cover never moves in any of them.

- **Days 1 and 2, looks.** The owner picks a favorite. If continuous motion looks like stutter, it is out.
- **Days 3 to 7, living with it.** Alternate days with it on and off.

Keep continuous spin only if all four hold:
1. The owner still prefers it on day 7.
2. No blank, frozen mid-jump or wrongly drawn widget all week.
3. No battery difference the owner notices between on and off days. A rough test, since one phone and one week prove little.
4. With Reduce Motion, and if the animation stops, it rests as a finished picture.

**If it passes, turn it on by default**, with a switch. I disagree with Design's "off by default if flawless": hiding what the owner asked for is talking them out of it.
**If it fails, ship one turn on touch.** That is still an animated vinyl widget, within [Apple's two-second guidance](https://developer.apple.com/design/human-interface-guidelines/widgets.md). The continuous version is outside that guidance even with public APIs, so the owner should choose knowingly.

## 2. Policy
**Vote: keep wallpapers, narrow them, and tell the owner it stays a gray area.** The [policy](https://developer.spotify.com/personal/documentation/policy) bars cover art as a standalone product and analysis "for any purpose". No design here makes a saved cover picture clearly allowed.

| Item | Least risky version |
|---|---|
| Matched Set | One cover on the Lock Screen with album, artist and Spotify logo beneath. No cover on Home by default |
| Saving | Only when the person taps Save. Keep no library of past pictures |
| Sharing | **Share album** sends the Spotify link. Do not add a "send picture" button; Photos already lets people send one |
| Top albums | Stop scoring. List albums in the order they first appear in Spotify's own top tracks |
| Statistics | No play counts, percentages, matches or recaps |

The scoring point is concrete. Our `rankAlbums` adds up points per track, which looks like a derived listening metric. First-appearance order is simpler and easier to defend, though it is still our reading of the data. It will change some people's order; albums with many mid-ranked songs drop.

**Web app now, with the owner's go-ahead to publish:**
1. Replace scoring with first-appearance order.
2. Replace "The more you play it, the bigger it gets" with "Your favorites, biggest first", and "Most played" with "Favorites". Spotify ranks by [affinity and gives no play counts](https://developer.spotify.com/documentation/web-api/reference/get-users-top-artists-and-tracks).
3. Change "Open in Spotify" to "Open Spotify", and add the Spotify logo by covers.
4. Add a small credit in empty space on saved wallpapers.
5. Add a short privacy page linked beside the existing Disconnect button.

Do this before January 7, when the updated terms take effect.

## 3. Matched Set
**Vote: yes, the main screen of version 1.** It gives the app one clear job. Three changes, because of how it will be used:

- **Default widget: Last played, not "Match my wallpaper".** The same album on lock, home and widget gives no reason to look twice. Keep the widget's *paper color* matched to the wallpaper while the *album* changes. The set still belongs together and the widget stays alive.
- **Show the owner both Home pictures side by side.** They asked for icons with the wallpaper behind. A faint empty record is Design's taste, not their request. Covers must stay one tap away.
- **Setting two wallpapers and a widget by hand is the hard part**, not choosing an album. Judge this screen by whether a friend finishes, not by how the preview looks.

**The five:** Sleeve, Ranked, Grid, Shelf, Poster. I accept Design's list over mine: these five look different from each other, while Wall and Spotlight resemble Grid and Ranked. Sleeve is today's Record layout, redrawn.
The cut applies to the native app only. Sleeve ships first; the other four wait for stage 4. The web app keeps all 11.

## 4. Last played
**Vote: planned ahead, never labeled, never blank.**

| Time since the last album | Widget shows |
|---|---|
| An hour | That album. No time or "now playing" |
| A day | Still that album until the next morning |
| Next morning onward, no listening found | One favorite a day |
| A week | Still one a day, from the saved plan |
| Sign-in expired or offline | The same plan continues; the notice is in the app only |

- Each refresh stores about seven days ahead. That number needs a memory test.
- **Not Skeptic's new album every 15 minutes.** It is technically sound, but a slideshow teaches people to stop looking. A change should mean "you played something" or "it's a new day".
- **Next:** tapping the record makes one turn and brings up the next recent album, then favorites. That choice stays until something new is played or the next morning. Tapping the cover opens the album page with **Open Spotify**.
- The app may say "Played Tuesday". The widget may not.

## 5. Friends
**Vote: five named people, one at a time, no public link.**

1. The owner texts: "I made an app that puts your Spotify albums on your phone. Want in? Send me the name and email on your Spotify account. It's in the Spotify app under your account settings."
2. The owner adds both in Spotify's dashboard under User Management. The email must match exactly.
3. The owner adds the friend in TestFlight as an **external** tester. Use the email the friend uses for TestFlight, which may differ from the Spotify one.
4. The owner texts: "You're in. Install TestFlight, open the invitation, then tap Continue with Spotify."
5. The friend signs in, saves the set, adds the widget.
6. The owner asks the next day: "Is the widget still there?" Fix whatever went wrong before inviting the next person.

Try the first friend with a free Spotify account; whether that works is still unproven.

**The sixth is told:** "Spotify only lets me add five people, and I'm full. If a spot opens, it's yours. Here's an album you'd like in the meantime." Then send the album link. If covers from Photos is ready in the native app, offer the app with that. No developer accounts, extra registrations or shared logins.

## 6. Version 1, in order
Nothing here is dated, because the owner's setup and Apple's review are outside our control.

| Stage | Owner holds | Owner must do |
|---|---|---|
| 0. Web fixes | A tidier app they already use | Approve publishing |
| 1. Spin proof | Real spinning widgets with a sample album | Finish the $99 signup; connect GitHub; put the Apple key in GitHub's secrets screen; live with it for a week |
| 2. My record | Last-played widget and turntable with their Spotify | Add the app's return address in Spotify's dashboard; approve the new permissions; use it for a week |
| 3. Matched Set | Wallpaper and widget that belong together. **Version 1 is complete** | Choose the Home picture; set it up unaided |
| 4. Friends, then four more layouts | A friend's phone with it on | Send the five invitations; submit the first build for Apple's review |

Request every permission at stage 2 so friends approve once. Sample mode is needed before stage 4, since Apple's reviewer cannot use the owner's guest list. Renew the build every 60 days from stage 1 onward.

**Not in version 1:** server, automatic wallpaper, Lock Screen widget, Control Center, Live Activity, night StandBy artwork, daylight highlights. Design's 48 daily lighting steps are lovely, but invisible to most people and a lot to test.

**I drop from my own proposal:** "Send a look". With five friends and one main design there is little to send. The album link does the job.

**Strongest objection:** Design's "Match my wallpaper" as the widget default. It makes the one thing seen every day never change, which turns a daily feature into decoration.

**What still decides success:** three of five friends keep the widget for a month. If not, stop adding features and enjoy it as a personal app.
