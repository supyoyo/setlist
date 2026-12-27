# Design direction for Setlist (native iPhone, Spotify only)

December 26, 2026. **[C]** = confirmed on a page I opened. **[M]** = from memory, check before building. **[J]** = my judgment. I made 12 lookups. Nothing here has been built or tried on an iPhone.

## The idea
**Lock the phone and the record is in its sleeve. Unlock it and the record is out.** Lock Screen, Home Screen and widget are three views of one object: one album, one paper color, one record. Setlist stops being a wallpaper editor with extras and becomes a maker of matched sets.

Three rules follow:
1. **The cover is a printed thing.** Never moved, faded, tinted, clipped or covered. Everything else is ours, so only the record, light and type may move.
2. **One color per album.** Calm paper, near-black ink, nothing else.
3. **If it needs explaining, cut it.** No streaks, badges, confetti, listening "personality", music notes or jokes in the text.

## Where I disagree with the plan
Do not make endless spinning the headline feature. Apple's widget guidance is animation of up to two seconds, to mark a change [C, [HIG](https://developer.apple.com/design/human-interface-guidelines/widgets.md)]. Constant spin relies on workarounds that an iOS update can break. Also, a plain black record barely shows rotation, because only its label visibly turns; at low frame rates that reads as a stutter [J]. Prototype the spin, look at it on a real phone, and ship it only as an off-by-default switch if it is flawless. The app's full-screen Turntable is where the record truly spins.

---

## Signature 1: the Sleeve widget
A cover with its record sliding out from behind it. One composition at every size.

### Shared drawing rules
- Cover: square, uncropped, 4 pt corners, as Spotify asks on small devices [C, [Spotify design](https://developer.spotify.com/documentation/design)]. **Never fill the widget with the cover**: the widget's round corners would clip it.
- Cover always in front, record always behind. No text, icon, gloss or button over the cover. Soft shadow falls outside it: 0/3/8 pt, black 25%.
- Record: near-black disc, 1 pt lighter rim, 5 groove bands, two opposite highlights, plain label in the album color, 3 pt spindle hole. Never put cover art on the label.
- Type: SF Pro. Title semibold, artist regular, nothing under 11 pt [C, HIG].
- Spotify mark: the full logo is at least 70 px wide; the icon alone (at least 21 px) is only for where the full one does not fit; clear space is half the icon's height [C]. Black or white, never green on album colors [C]. Treat px as pt.
- Spotify asks layouts to allow 25 characters for an album and 18 for an artist, with full text available if shortened [C]. The app page shows it in full.

### Sizes (points, for a 393 x 852 phone; scale for others)
| | Small 158 x 158 | Medium 338 x 158 | Large 338 x 354 |
|---|---|---|---|
| Cover | 98, at (14, 14) | 130, at (14, 14) | 218, at (16, 16) |
| Record | 96 across, center (100, 63) | 120 across, center (144, 79) | 210 across, center (215, 125) |
| Title | 13 pt, 1 line, x 14 to 112, y 118 | 15 pt, 2 lines, x 220 to 324 | 22 pt, 2 lines, from y 250 |
| Artist | 11 pt, 1 line | 13 pt, 1 line | 15 pt, 1 line |
| Spotify | 21 pt icon, bottom right, 14 pt margins | 70 pt logo, bottom right | 70 pt logo, bottom right |

Widget sizes are from Apple's table [C]. Do not add lists or track names to Large; a bigger record is the point.

iOS 27 has a 4 x 6 extra-large widget in Apple's own apps [C, [9to5Mac](https://9to5mac.com/2026/10/14/ios-27-adds-brand-new-widgets-for-your-iphones-home-screen/)]. Apple's guidance is inconsistent: its table says iPhone does not support it. **Check in Xcode.** If open to us, it becomes a full Turntable.

### Modes
| Mode | Design |
|---|---|
| Light | Paper background (light tint of the album color), ink text |
| Dark | Deep version of the color, off-white text, record rim at 18% white so black does not vanish into dark |
| Tinted, Clear | iOS removes our background and makes ordinary images solid white. Mark the cover `fullColor`: Apple reserves that for media such as album art [C, [Apple](https://developer.apple.com/documentation/widgetkit/optimizing-your-widget-for-accented-rendering-mode-and-liquid-glass.md)], and it keeps Spotify's cover unaltered. Redraw the record as glass: disc 16% white, grooves 28%, rim 45%, label 55%. All text and the Spotify icon white |
| StandBy, day | Uses the small widget, enlarged, background removed [C]. Cover and record larger, title only at 17 pt, 18% rim on black |
| StandBy, night | iOS turns everything one red [C]. **Leave the cover out**, so it is not recolored: a thin line-drawn record, title and artist large. Bright elements only |
| Lock Screen | No cover, since iOS would remove its color. One rectangular widget: small line record, album, artist. Second release |

Placeholder: empty sleeve and record in gray. No spinner. Offline keeps the last album, with no warning.

### Alive without continuous motion
1. **Light through the day.** The highlight sits low left in the morning, overhead at noon, low right in the evening. The label turns 15 degrees with each step. About 48 prepared steps cover a waking day. A single refresh can deliver a whole timeline [M], so this avoids the refresh limit without a server.
2. **One turn on touch.** In "A record a day" mode, tapping the exposed record (target at least 44 pt wide) moves to the next album. The record tucks in, the cover changes in a straight cut while the record is hidden, then the new record slides out with one easing turn. Under two seconds. Tapping elsewhere opens that album in Setlist.
3. **A new record each morning.** The change happens at 5 am, unseen. No notification.

Reduce Motion: straight cuts only. Skip "now playing": a widget showing the wrong song feels broken.

### Settings (only two)
**Album:** Match my wallpaper (default) / A record a day. **Background:** Album color / Black.

---

## Signature 2: the Matched Set
The app opens here. A set has:

- **Lock Screen: in the sleeve.** Flat album color. Cover 78% of screen width, starting at about 38% of screen height, clear of the clock and bottom buttons. A sliver of record, 10% of its width, shows above the sleeve.
- **Home Screen: out of the sleeve.** Same color and no cover: one oversized record rising from the bottom right, 1.5 screen widths across, tone on tone with only 6 to 8% contrast. Icons stay readable, and no icon covers any artwork. Today's Home preview, icons over a collage, is the weakest screen in the app. Keep "Covers" as a choice, not the default.
- **Widget:** the same album, slightly lighter than the wallpaper.

### Why "slightly lighter", not invisible
A widget that vanishes into the wallpaper is tempting, but wallpaper dimming, picture compression, iOS edge highlights and unknown widget position could each show a seam [M]. A near miss looks like a bug. Make the widget deliberately about 5% lighter, like a card on matching paper. It works anywhere on the grid. Test a truly invisible "Blend" on the owner's phone; add it only if perfect. Matched sets need **flat color**, so remove Soft gradient here.

### Color
Take the album's main color, then fix lightness and limit strength (OKLCH): Paper L .90, C up to .05; Deep L .24, C up to .06; dark widget L .20. Ink must reach 7:1 contrast. Gray covers get warm paper, not an invented hue. Spotify itself recommends drawing background color from the artwork [C].

### The honest limitation
I know of no public way for an app to set wallpaper or place a widget [M]. A daily-changing widget would drift from a fixed wallpaper, which is why "Match my wallpaper" is the default. "A record a day" uses neutral paper.

### Screen layout
Full-height phone preview, no fake icons unless held. Swipe sideways to change album. Below it: album name, artist, Spotify logo. Then three small previews (Lock, Home, Widget) that switch the main view, a **Style** button, and one main button, **Save set**. Style opens a half sheet: Layout, Color, Time range. Everything previews live.

---

## Signature 3: the Turntable
For a phone on a stand, and the only place with real motion.

- **Portrait:** sleeve 74% of width in the lower half; the record rises behind it with 60% showing. **Landscape:** sleeve left, record right, half overlapped by the sleeve; clock in the top right.
- **Opening, 1.6 seconds:** sleeve is already there; the record slides out (0.8), arm swings over (0.5), a light tap in the hand as it lands, spin eases up to speed (0.3). Closing is a quick fade of the whole screen, never the cover alone.
- Record turns at a true 33 1/3 rpm, highlights stay still, and only label and tiny surface marks rotate. Touch slows it with weight; letting go restores speed. The arm never crosses the cover.
- Controls fade after 4 seconds, leaving record, cover, title, Spotify logo and time. Tap to bring them back. Keep the screen awake; after 30 minutes shift everything by a few points to protect the display.
- Button: **Open Spotify**. Spotify lists "Open Spotify", "Play on Spotify" and "Listen on Spotify"; today's "Open in Spotify" is not on that list [C].
- No crackle sound, and no syncing with playback. Spotify's policy bars syncing recordings with visual media [C, earlier research].

---

## A friend's first two minutes
**Before the link.** The owner must first add the friend to Spotify's list, so the invitation is two messages:
1. "I made an app that turns your Spotify albums into a wallpaper. Which email is on your Spotify account?"
2. After adding them: "You're in. Open this on your iPhone." plus the TestFlight link.

Do this in that order so no friend reaches a refusal. The Client ID is built in; **friends never see today's five-minute developer setup**. Another agent is checking whether the owner uses one of the five places and whether friends need Premium.

| Time | What they see |
|---|---|
| 0:00 | TestFlight opens. Someone new to it installs that first, which may add a minute |
| 0:35 | Setlist opens on a finished sample set, not a tour. "Your albums, as a matched set." Button: **Continue with Spotify**. Below: **Look around first** |
| 0:45 | Spotify's own sign-in sheet. Beforehand, one line: "Setlist only reads your top music. It can't change anything." |
| 1:00 | The sample cover is replaced by their top album in the same place. No quiz: the set is already made |
| 1:10 | **Save set**. The Photos permission appears only now, and only to add pictures |
| 1:20 | "Set your wallpaper": three illustrated steps, one at a time, with **Open Photos** |
| 1:45 | "Add the widget": hold the Home Screen, tap Edit, Add Widget, Setlist. When they return, the app checks whether it was added [M] and shows their set with **Done** |

Two minutes is the target; three is more honest for someone new to TestFlight. If they stop early, a single "Finish your set" line remains. No notifications.

### Not on the list yet
Spotify may let someone sign in and only then refuse the data [M]. Test with a real unlisted account. Treat this as a waiting room, not an error:

> **You're not on the list yet**
> Spotify limits how many people can use Setlist. Ask whoever invited you to add the email on your Spotify account.
> **[Send my Spotify email]** opens a message: "Could you add me to Setlist? My Spotify email is" and they fill it in.
> **[Check again]**
> *Use covers from Photos instead*

It keeps their sample set on screen, checks again when reopened, and moves straight to their albums once accepted. Do not say "error", "403" or "developer". Do not promise a place: the app cannot tell "not added" from "list full". Losing the connection has its own message, so people are not sent to the owner by mistake. When all five places are used, the owner should not send the link as though it will work; Photos covers still give that person the wallpaper, record and widget.

### Sharing one finished wallpaper
A **Send to a friend** button on the saved screen, using the normal iPhone share sheet. It sends the full-size Lock Screen picture, ready to use, plus one line: "Album, by Artist" and the Spotify album link. No Setlist advertising, no "join me", no invite link. **The friend needs neither the app nor a place on the list.** The picture carries a small credit under the sleeve: album, artist, Spotify logo, like a museum label.

---

## Spotify attribution
- Under every large cover: title, artist, 70 pt logo, one tap to that album. It should read like the back of a sleeve.
- In dense lists, the icon may be used where the logo is established. Collages get one logo in the empty color area, never across covers.
- A widget tap likely has to pass through Setlist before Spotify [M], so the album page it opens must show **Open Spotify** immediately.
- **Unresolved:** a saved picture cannot itself link to Spotify, and clocks or icons can cover collages. A credit line is a good-faith step, not proof of compliance. Matched Set lowers this risk because its Home picture has no artwork.

## What should go
| Today | Change |
|---|---|
| Two floating button columns, with Vinyl mixed into Lock/Home | Remove. Turntable opens from the album itself |
| Surprise, Undo and View always visible | Swipe replaces Surprise; Undo appears only after a change; tap the preview for full screen |
| Four tabs and a hint sentence per layout | One Style sheet, no hints |
| 11 layouts | Five: Sleeve, Ranked, Grid, Shelf, Poster. Drop Spiral, Scatter, Steps, Wall, Spotlight, Solo |
| Eight or more colors, custom picker, gradient switch | Paper, Rich, Deep, Black |
| "Spotify settings" as the loudest item | Small account icon |
| "33 1/3 rpm" on the label | Remove invented print; title and artist only |
| Wide display font, baby-blue chrome | Keep the font for the wordmark; SF Pro elsewhere; chrome takes the set's paper color |

## Delight worth building
The record out of its sleeve after unlock. Light moving over it during the day. The weight when a finger slows the disc. A soft tap as the needle lands. The app icon in the owner's chosen paper color, later. Nothing announces itself.

## Ranked plan
| # | What | Why | Effort | Risk |
|---|---|---|---|---|
| 1 | Matched Set as the whole app | A clear identity; fixes cluttered Home | M | Low |
| 2 | Sleeve widget, all modes | Seen daily; dark, clear and StandBy are where others look unfinished | L | Medium |
| 3 | Friend path and waiting room | The five-person list otherwise feels like a fault | M | Medium |
| 4 | Remove most controls | Biggest quality gain for the work | S | Low |
| 5 | Daylight and one-turn motion | Alive with no server or workaround | M | Medium |

Polish Turntable next; it already mostly exists.

**Do not:** build a server for the widget, headline endless spin, put covers under icons, chase now playing, clip a cover to the widget, or ask friends to make developer accounts.

**The one bet:** Matched Set, "in the sleeve when locked, out when unlocked". If only one new thing ships, ship that.

## Check on a real phone first
1. Cover stays full color in Clear and Tinted.
2. Record rim visible in StandBy and Dark.
3. Forty-eight daily steps arrive reliably.
4. Card and wallpaper colors relate well with wallpaper dimming on.
5. What an unlisted Spotify account actually sees.
6. Longest album names, largest text size, smallest supported phone.
