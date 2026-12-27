# An animated vinyl widget: what is possible

15 searches and page reads, December 26, 2026. "Confirmed" means a page I opened says it. "Inferred" or "from memory" means it does not, and needs checking before money or time is spent.

## Short answer
Setlist cannot put a widget on the Home Screen, because it is a web app. MD Vinyl can because it is a native app. What works today is the Record view inside Setlist: a full-screen turntable for a phone on a stand.

## MD Vinyl
Confirmed, from its [App Store page](https://apps.apple.com/US/app/id1606306441):
- A virtual turntable in the app that spins with the music, plus widgets, including an extra-large one and one called "Now Spinning".
- Works with Apple Music, Spotify and Roon. Needs iOS 16.4 or later.
- Free with ads. In-app purchases of $1.99, $2.99 and $14.99 (Pro).

Not confirmed: Live Activity and StandBy. The page does not mention either, and one further search found no source. Whether the widget turns continuously or moves in steps is not stated either.

## How a widget can appear to spin
Confirmed:
- An [Apple engineer on the developer forum](https://developer.apple.com/forums/thread/720640) says GIFs are not natively supported in widgets, and suggests a custom font swapped by a timer about once a second.
- In the same thread a developer reports that `clockHandRotationEffect`, the clock-hand rotation trick, was disabled in Xcode 14.
- [Hackaday](https://hackaday.com/2025/05/17/animated-widgets-on-apple-devices-via-a-neat-backdoor) describes a smoother method worked out from Apple's own clock widget, and warns that it may not last. The [sample project](https://github.com/brycebostwick/WidgetAnimation) says it uses public APIs, runs at 8 frames a second and can reach 30.

The two sources differ on "private" or "public", so read the sample's code before relying on it.

Inferred: MD Vinyl uses a trick of this kind. I found nothing that says which. Risks are that an iOS update breaks it, that App Review refuses it if a private API is involved, and battery use.

## Can a Home Screen web app have a widget?
No, as far as I can find. This is inferred from absence: the detailed [iOS web app compatibility notes](https://firt.dev/notes/pwa-ios/) do not list widgets or Live Activities, and say even manifest shortcuts are not supported on iPhone. I found no Apple page that states it outright.
The same notes confirm that keeping the screen awake works from iOS 16.4, and in installed web apps from iOS 18.4. On an older installed copy the phone will dim as usual.

## What a native version would take
Confirmed:
- [Apple's free account](https://developer.apple.com/support/compare-memberships) can run an app on your own phone, but it expires after 7 days and must be installed again from Xcode. Limit: 3 devices, 3 apps each. Advanced capabilities need the paid membership.

From memory, not checked here:
- Xcode needs a Mac. The paid membership is $99 a year.
- A widget is an extension inside an app. A simple one should install with free signing, but would stop after the same 7 days. Sharing data between app and widget normally uses App Groups; check that your free account offers it.

Estimate for an experienced iOS developer: 1 to 2 weeks for an app with sign-in and a still or stepping widget; 1 to 2 more for a smooth spin, with the risks above. This is a judgment, not a quote.

## Real "now playing"
Confirmed: Spotify's [currently playing call](https://developer.spotify.com/documentation/web-api/reference/get-the-users-currently-playing-track) needs `user-read-currently-playing` or `user-read-playback-state`. Setlist asks only for `user-top-read`, so everyone would have to approve again.
Inferred: it would work on a personal developer app. That page shows no such limit, but I did not open the [February 2026 migration guide](https://developer.spotify.com/documentation/web-api/tutorials/february-2026-migration-guide), so check it first.
What it needs in the Record view: the extra permission, a request every 10 to 15 seconds while the view is open, handling for "nothing playing" and for songs not on an album, and a stop when hidden. About a day of work. Worth it only if the phone will really be used as a desk display.
A widget could not poll that often. iOS decides when widgets refresh (from memory), so its album could lag behind the music.

## Spotify's rules on artwork
Confirmed, from the [design guidelines](https://developer.spotify.com/documentation/design): keep artwork in its original form, with no cropping, overlays, blur, distortion or animation. Corners are rounded 4px on small screens. Artwork must link back to Spotify and carry the Spotify logo. Taking a background color from the artwork is the suggested approach.
The [developer policy](https://developer.spotify.com/policy) also bars syncing recordings with visual media and copying a core Spotify experience.

So a round, spinning label cut from the cover would break the rules twice. In the Record view the cover never moves, nothing overlaps it, and the label is plain color with text. When albums change, the cover is swapped only while the record is hidden behind it.

Two points to decide:
- The view has an "Open in Spotify" link but no Spotify logo. The guidelines ask for the full logo beside artwork, across the whole app and not only here.
- Turning a record in time with Spotify playback might count as syncing. Ours is not tied to any sound.
