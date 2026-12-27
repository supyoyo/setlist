# Skeptic, round 2

December 27, 2026. Nothing here has been tested on a phone. "Confirmed" = read on the linked page, through a summarizer. Thresholds are my judgment.

## Corrections to my first file
- **The owner does not count toward the five.** [Confirmed](https://developer.spotify.com/personal/documentation/web-api/concepts/user-management): owner plus five others, six people. I had left this open.
- **The 250,000-user rule is gone.** [Confirmed](https://developer.spotify.com/business/documentation/web-api/references/changes/december-2026): removed this month. A registered business, verification and approval are still needed, so the practical answer for this owner stays no.
- **Several Client IDs for one app** is not merely risky: [policy VII.2](https://developer.spotify.com/personal/documentation/policy) allows one per app. ios.md was right. That also rules out my "keen friend registers their own" idea inside our app unless Spotify agrees in writing.

## 1. The spin
**Vote: yes to a one-week proof, first, before any other app work.** It is the owner's main request and the biggest unknown. My two-day trial was too short to judge battery or daily annoyance.

Build three widgets side by side with sample art: still, 8 and 15 frames a second. Use the public timer-font method only, never the hidden clock-hand call in the sample repository. Cover still; only the label mark and groove light move.

**Keep it if all six pass:**
1. No jump at the loop, judged at arm's length by the owner on at least 9 of 10 glances.
2. Never blank or stuck in seven days, including after a restart.
3. Battery: three days spinning against three days still, similar use. No visible difference the owner minds, and Setlist is not among the top battery users.
4. Looks finished when paused, in Low Power Mode, Dark, Clear and Tinted.
5. Smooth in both small and medium, with other widgets on the page.
6. After a week the owner would still choose it over the still one.

**If it passes, it is ON by default**, with a still option and automatic still for Reduce Motion. I disagree with "off by default" in design.md: hiding the requested feature is a quiet no.
**If it nearly passes,** try once more at the other frame rate, for at most three days.
**If it fails,** ship one full turn on tap and when the album changes, and keep real spinning in the turntable. That is still an animated vinyl widget. Retry after the next major iOS, not continuously.
A new iOS that breaks it: switch to still in the next build.

## 2. Artwork policy
**Vote: keep wallpapers as a private, personal extra; do not distribute artwork.** No design makes a saved cover-art picture clearly compliant. The rules, confirmed on the [policy page](https://developer.spotify.com/personal/documentation/policy) effective January 7, 2027: link back and attribute (II.4.1, II.4.2), no artwork as a standalone product (II.4.3), no analysis or derived listening metrics (III.13). How far they reach here is my reading, not a ruling. The realistic downside is losing Spotify access for the whole app.

| Part | Least risky version that keeps it |
|---|---|
| Matched Set | Lock: one whole cover, with album, artist and Spotify logo below. Home: record and color only, no artwork. Widget: tap leads to the album page with **Open Spotify** |
| Saving | Only when the person taps Save. No automatic pile in Photos. Credit in the picture is good faith, not a cure: a picture cannot link |
| Sharing | Share the album's Spotify link, or the look (layout and color). **No button that sends the finished picture to someone else** |
| Collages | Optional, owner-chosen, one credit line. Never the default |
| Albums from top tracks | Keep Spotify's own track order; list each album where it first appears. No score, no play counts, no claims. Better still, let people pick |
| Saved copies in the app | A small rolling set of recent covers, cleared on disconnect |

**Change in the web app now:**
1. Replace the scoring in `rankAlbums` with first-appearance order. Today it adds up a weighted score per album, which is the part closest to a "derived metric".
2. Fix claims that are not true: "The more you play it, the bigger it gets", "Most played" and "Your top 24 albums". Use "Albums from your top songs" and "Spotify's order".
3. Add the full Spotify logo wherever covers from Spotify show, and a link to each album. I found a link only in the record view.
4. Change "Open in Spotify" to "Open Spotify" (design.md confirmed the approved wording).
5. Add a credit line to saved pictures.
6. Add a short privacy page. The app already has Disconnect; make sure it also clears cached Spotify covers.

These are small. Do them before more friends join.

## 3. Matched Set
**Vote: yes, main screen of version 1, with one layout: Sleeve.** design.md changed my mind. It gives the app one idea, and its Home picture holds no artwork, so it is both prettier and lower risk.
Guard: the owner asked for a wallpaper *behind* a full page of icons. The record does that, but show it to them before building; keep "Covers" as an option later.

**The 11-to-5 cut does not apply to version 1**, which has one. It applies to the later wallpaper stage. My five: **Sleeve, Ranked, Grid, Wall, Poster.**
- Wall over Shelf: it fills the page behind icons, which the owner asked for.
- Poster over Spotlight: Spotlight is close to Ranked, and Poster has natural room for a credit.
The web app keeps all 11, so nothing is lost and the owner can overrule.

## 4. Last played and the widget
**Vote: default to the last album played; never print "now playing", "last played" or a time on the widget.** product.md is right that this mostly dissolves the refresh problem. One caveat: if a refresh is late and a newer album has played, the picture is behind. Without a label it is not a false claim.

| Since last play | Widget shows |
|---|---|
| An hour | That album |
| A day | Same album, unlabelled |
| A week | Same album. No nagging, no automatic switch |
| Sign-in expired | Same album, with "Sign in to update" in the text area, never on the cover |
| Disconnected | Empty sleeve; Spotify data cleared |

- **Next:** steps through up to 12 recent, different albums already on the phone. No network needed. A newly played album returns it to the front at the next refresh.
- **Preloaded albums:** the same 12. A timed "records through the day" is a later setting, not version 1.
- **"Updated 2:10 PM"** belongs inside the app only.
- **Match my wallpaper** is a choice, not the default: a fixed widget makes the refresh work pointless.
- One shared sign-in routine for app and widget, since a replaced token can sign both out.

## 5. Friends
**Vote: five named friends, external TestFlight by email, one at a time. No public link.**
1. Owner messages: "I made an app that puts your Spotify albums on your iPhone. Want in? Send me your full name, the email on your Spotify account, and the email you use for TestFlight."
2. Owner adds the name and Spotify email in Spotify's dashboard, under User Management. It must match exactly.
3. Owner adds the friend as an external tester in App Store Connect.
4. Owner messages: "You're in. Install TestFlight, open the invitation from Apple, then open Setlist and tap Continue with Spotify."
5. Friend approves, sees their album, adds the widget.

First friend: someone patient, ideally with free Spotify, to settle whether that works. Add the other four only after that person finishes unaided.

**Sixth person:** "Spotify only lets me add five people and it's full right now. I'll tell you if a place opens." Do not send the app. In the app, an unlisted account sees: "You're not on the guest list yet. Ask the person who invited you to add your Spotify email." with Check again. Owner may free a place; Spotify says that can take a couple of hours.

## 6. Version 1 and order
**Vote: version 1 is the widget, the turntable and one Matched Set.**

| Stage | Owner holds | Owner does personally |
|---|---|---|
| Now | Corrected web app | Approve the wording |
| 0. Proof, one week | Three sample widgets on their phone; one Matched Set picture | Finish Apple enrollment; connect a private GitHub repository; create the Apple upload key and paste it into GitHub's secrets, never chat; install TestFlight; judge the spin |
| 1. Their own app | Real last-played widget with the winning motion, Next, turntable, sign-in, disconnect | Add the app's return address in Spotify's dashboard; approve; use it for two weeks |
| 2. Matched Set | Lock and Home pictures that match, Save | Set the wallpaper; say whether the Home record is right |
| 3. Friends | The app on friends' phones | Collect details, add five people, answer questions, submit for Apple's first review with sample mode on |
| 4. Four more layouts | Ranked, Grid, Wall, Poster | Pick and overrule |

Stages 1 and 2 together are version 1. Friends do not wait for stage 4.
Gate between 1 and 2: 14 days with no blank widget and no unexplained sign-out.
Upkeep: a new build about every 60 days, and a Spotify sign-in every 180.

**Outside version 1:** Shortcuts wallpaper, Lock Screen widget, Control Center, 48 daily light steps, records through the day, sending looks, server.

**What I would drop from my own proposal:** the 24-album daily rotation as the headline feature. Last played is simpler and means more.

**What changed my mind:** last played (product), Matched Set (design), the week-long proof and the private-versus-public API finding (ios).

**Strongest objection:** design.md's "Send to a friend", which sends the full-size finished picture to people with neither the app nor a place. That is the clearest case of handing out cover art as a product, and a credit line does not fix it. Send the album link.

Also: in product.md, "motion after reliability" puts the owner's main request fourth. In design.md, forty-eight light steps add test work for an effect few will notice. In ios.md, the automatic wallpaper test should not hold up stage 0.
