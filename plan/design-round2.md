# Design, round 2

December 27, 2026. Three page reads: Spotify's policy twice, the animation sample once. **Read** = on a page or in our code. **Judgment** = mine. Nothing was built or run on a phone. The policy points are a careful reading, not legal advice.

## Votes
| # | Vote | One-line reason |
|---|---|---|
| 1 | Yes, spin proof first, one week | The owner asked for it; only a real phone can settle it |
| 2 | Default wallpapers carry no cover art; the cover lives in the widget | Best way to keep the look and lower the policy risk |
| 3 | Matched Set is the wallpaper area, not the first screen of version 1 | A last-played widget changes too often to be tied to a wallpaper |
| 4 | "Last played", never dated, then a daily favorite | Always true, never blank |
| 5 | Email first, link second, one friend at a time | Nobody should meet a refusal |
| 6 | Proof, then personal, then wallpapers, then friends | Each stage leaves something usable |

## 1. The spinning widget, done properly

### My round 1 layout would have failed
I tucked the record so far behind the cover that its label was hidden. A plain black disc turning with a hidden label looks still. **The label must be fully visible.** New layout, for a 393 x 852 phone, in points:

| | Small 158 x 158 | Medium 338 x 158 | Large 338 x 354 |
|---|---|---|---|
| Cover | 80, at (14, 14) | 120, at (14, 19) | 180, at (16, 16) |
| Record | 80 across, center (108, 54) | 120 across, center (156, 79) | 180 across, center (228, 106) |
| Label | 26 across | 40 across | 60 across |
| Text | below, from y 106 | x 228 to 324 | below, from y 216 |

The cover stays in front, untouched and still. The record is behind it, about two thirds showing. The Spotify mark stays at bottom right as in round 1.

### What turns
- **Moves:** the label's own print, a two-tone half circle with one small off-center dot; and one very faint pair of marks in the grooves, about 6% contrast.
- **Stays still:** highlights, disc edge, shadow, cover, all text. On a real turntable the light stays put while the record moves beneath it. Highlights that spin are what makes cheap vinyl widgets look false.
- **Never on the label:** cover art, or names too small to read.
- **Speed:** one turn every 10 seconds, using the iOS agent's public timer-and-font method. It is slower than a real record but far smoother at low frame rates: 2.4 degrees a step at 15 frames a second. It should feel calm, not busy.
- **No link to playback.** It does not start or stop with the music.
- **Text says nothing about motion.** No "now spinning".

### If motion is unavailable
The same picture, resting with the label print at a pleasing angle. Use it for Reduce Motion, and wherever tests show motion misbehaves: Low Power, Clear, Tinted, StandBy or Always On. Nothing should look paused or missing.

### The proof: one week on the owner's phone
Build three identical widgets labelled only A, B and C: still, 8 frames, 15 frames. Use original sample art. Also include the tap version, one eased turn in under two seconds.

**Keep the spin, on by default, if all five are true:**
1. **The owner prefers a moving one** on day 1 and again on day 7, choosing by letter.
2. **It stays smooth.** In 5 glances a day for 7 days (35), at most one shows a freeze, jump or visible loop seam, and none is blank.
3. **Battery is normal.** Three days with it and three without, similar use; no more than about 3 percentage points extra per day. Rough by nature, so repeat if close.
4. **It recovers** after restart, update of the app, and a night on the charger.
5. **It rests well** in every mode listed above.

If 15 frames fails but 8 passes, use 8. If both fail, use the one-turn-on-tap version. If only the owner's taste fails, still wins. **The owner decides point 1; the rest are pass or fail.** Repeat the checks on each major iOS update, and keep a switch.

This changes my round 1 position. I said "off by default". If it passes, on by default is right, because it is what was asked for.

## 2. Least risky wallpaper design
**What the policy says (read, [policy](https://developer.spotify.com/policy.md), effective January 7, 2027):** covers and names need Spotify attribution and a link back (II.4.1, II.4.2). They may not be offered as a standalone product (II.4.3). Analyzing Spotify content is barred, and "derived listenership metrics" are named (III.13). Wallpapers are not mentioned. II.5 is about streaming apps, so I do not rely on it here.

**Reading:** a saved cover picture cannot hold a live link, so it is the most exposed part of Setlist. Small and private does not cure that.

**Revised Matched Set:**
- **Lock Screen:** our own drawn record on the album's color, with a plain label. No cover, no names.
- **Home Screen:** the same record, larger and very faint, as in round 1.
- **Widget:** the actual cover, whole, with the Spotify mark and a route to the album.

So the wallpaper is the room and the widget is the picture on its wall. The set still feels like that album, and the pictures contain no Spotify artwork. One leftover question: the color comes from the cover. Spotify's design page suggests doing that for backgrounds, though III.13 is broad.

**Cover wallpapers stay** as a personal option called "With covers", not the default. The owner has them and loves them. Add a credit line: album, artist, Spotify logo. Its exposure is lower with the credit, not gone. The owner should choose this knowingly.

**Saving:** user-started, one picture at a time. No bulk export of covers. Our art-free pictures can be saved freely.

**Sharing, revised:** drop my round 1 idea of sending the full cover wallpaper. "Send to a friend" sends the **art-free** wallpaper plus the album's Spotify link. The friend still gets something usable, needs no app or list place, and reaches the real cover on Spotify. Product's "Send a look" is good later.

**Top albums:** our code now computes its own score from each track's position (`score += 1/sqrt(i+4)`, line 512). That is close to the "derived metric" wording. Safer: keep **Spotify's own order** and list each album where its first track appears. No scores, counts or "most played". Call it "From your top tracks". Grouping is still a mild gray area.

**Change in the web app now (all small):**
1. Replace the score with Spotify's own order.
2. Change "The more you play it, the bigger it gets" to "From your top tracks, in Spotify's order." Rename "Most played" to "Spotify's order".
3. Remove "By color", which analyzes covers to sort them.
4. Add the full Spotify logo and an album link beside displayed covers. I found no logo in the markup.
5. Change "Open in Spotify" to "Open Spotify".
6. Add the art-free set, and make "With covers" a clear choice.
7. Add a short privacy page, and make sure Disconnect removes stored Spotify data, not just the sign-in.

## 3. Matched Set and the layouts
**I concede the first screen.** Version 1 opens on the Turntable showing your album, because that is where a widget tap lands. One button there, **Make a wallpaper**, opens the Matched Set. It is the default and most prominent choice in the wallpaper area.

The 11-to-5 cut applies to the iPhone app only. The web app keeps its 11.

**The five:** Record (the art-free Matched Set), Ranked, Spotlight, Grid, Poster. The last four are "With covers". Poster earns its place because names sit beside each cover. I give up Shelf for Product's Spotlight. Ranked should now be described as "in Spotify's order".

## 4. What the widget shows
Ask Spotify for the current track, then the latest played one. Podcasts and unknown items keep the previous album.

| Time since that album was seen | Widget |
|---|---|
| An hour | That album. No time, no "now playing" |
| A day | The same album until 5 am after a full day has passed |
| A week | One record a day from eight albums among your top tracks |
| Offline or signed out | Keep turning through what is stored; never blank, never an error on the Home Screen |

As soon as something new is played and seen, it returns. The title is always just album and artist, so nothing shown is false. "Last updated" belongs inside the app.

**Next button:** the exposed record is the button, target at least 44 points wide. It moves through the current album plus eight preloaded ones, with the cover changing in a straight cut. The choice holds until a new album is seen or until 5 am. There is no arrow icon at first; the app shows one short demonstration.

**Color:** white or near-black by default, since the album changes. "Match my wallpaper" pins one album and turns on its color. This corrects my round 1 default, which would have hidden the last-played feature.

**Storage:** nine small covers held as a temporary cache, replaced as albums change and deleted on Disconnect.

## 5. Five friends, exactly
**Owner, for each friend:**
1. Send: "I made an iPhone app that puts your Spotify albums on your Home Screen. Want it? Send me your full name, the email on your Spotify account (Spotify app, Settings, Account) and the email you use for TestFlight."
2. Spotify dashboard, Setlist, User Management: enter name and Spotify email, Add user.
3. App Store Connect, TestFlight, Friends group: add the second email.
4. Send: "You're in. Install TestFlight, open Apple's email on your iPhone, tap Accept, then Install. Open Setlist and tap Continue with Spotify."
5. Wait until they see their own album before adding the next person. Choose someone with a free Spotify account early, because that is still untested.

The exact Settings path for the email needs checking.

**Friend:** sample record, Continue with Spotify, Agree, own album on the Turntable, then a three-picture guide to adding the widget. Wallpaper is offered afterward, not during setup.

**The sixth is told by the owner:** "Spotify only lets me add five people and it's full right now. If a place opens, it's yours. Meanwhile, here's a wallpaper I made." Send the art-free picture and link. Do not send the app invitation. Do not suggest making a developer app.

**In the app, for an unlisted account:** "This Spotify account isn't on the list yet. Check that you signed in with the email you gave, or ask whoever invited you." Buttons: Check again, Use a different account, Look around with samples.

## 6. Version 1, in stages
| Stage | The owner holds | The owner must do |
|---|---|---|
| 0. Proof, one week | A, B, C widgets on their phone, sample art | Finish Apple enrollment, connect GitHub, place keys directly in GitHub's secrets screen, install TestFlight, give a yes or no after a week |
| 1. Mine | Sign-in, last-played widget in small and medium, Turntable, sample mode | Add the app's sign-in address on Spotify, sign in once, use it for a week |
| 2. My set | Art-free Matched Set, save, and "With covers" choices | Pick favorites; decide on cover wallpapers knowing the risk |
| 3. Friends | A version five people can install. **This is version 1** | Submit for Apple's review, add friends one by one, keep Premium active |
| Later | Large widget, StandBy polish, clear-mode polish, look sharing, automatic wallpaper | Renew sign-in every 180 days; a new build about every 60 days |

The web app changes in section 2 can go ahead now, beside stage 0. Approve all needed Spotify permissions in stage 1 so nobody has to approve twice.

**I drop from my own proposal:** light that moves over the record during the day. It is subtle work that nobody asked for, and it would compete with the spin.

**Strongest objection to another agent:** Skeptic's two-day trial for the spin is too short and starts from doubt. Two days cannot show battery cost, a restart or whether the charm lasts. A week costs little and gives the owner's request a fair hearing.
