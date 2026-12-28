# Direction: one record out
From a four-person workshop, December 27, 2026. **Proposed, not yet approved by the owner.**

**Setlist is a crate of your own records, with one always left out for you.** It stays out until you have heard it, then the next one comes out.

- **Lock Screen:** flip through the crate. Exists, unchanged.
- **Home Screen widget:** the one record that is out. A tap opens it in Spotify. As it is played, the record rises from the sleeve and the widget says where you stopped, "6 of 11".
- **App:** fill and save the crate.

Which record is out: the album last started and not finished; otherwise a forgotten favorite. An ignored one goes back after a few days without a notice. If the place is uncertain, show no number. Covers stay whole. Never claim that the widget matches the wallpaper. No statistics, streaks or reminders.

Rejected: several records at once (a list, not a suggestion), opening the album on the wallpaper, Back Tap, spinning as the main idea, playing one side.

## Test before building, in the web app
Permission `user-read-recently-played`; ask to reconnect if the saved sign-in lacks it, and never block wallpapers because of it. A play counts only if its context is that track's own album, type album, 6 or more tracks. An album counts as started after three plays in order from track 1 or 2, and as finished with one track left (two from 15 tracks). Spotify returns only the last 50 plays, so after a gap hide the number.
One week. Pass: at least three of the records that were out got played, at most one wrong place in ten. If albums are rarely left midway, keep the forgotten record and drop the place.
Also to prove on the real iPhone: whether a tap can open at the right track.

## Spotify's rules, effective January 7, 2027
The owner must decide knowingly. Artwork and names must appear with Spotify's logo and link back; covers may only be resized; lasting copies are not allowed. Wallpapers are not mentioned, but conflict with this on a plain reading. Sign-ins end after six months. Real Spotify data may not go into AI tools: use only the invented albums in `iphone/fixtures`.
