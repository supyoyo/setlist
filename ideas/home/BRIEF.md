# Workshop: rethink the Home Screen, wallpaper only
The owner dropped the widget ("just wasted space") and now says: "Without the widget completely rethink the Home Screen. Convene a workshop and present me with a few ideas for the Home Screen."

Setlist turns their most played Spotify albums into wallpapers. The Lock Screen is settled and loved: a wooden crate, one album lifted out with its colored record behind it, wall color from the album, tap to flip. See /home/claude/setlist-work/ideas/one-record/img/lock0.webp to lock7.webp.

The Home Screen is ONE still picture behind other people's app icons. Nothing on it can be tapped except apps. Six rows of four icons with white names, or widgets, may cover rows 1 to 6; the dock has its own glass. Free zones: the strip above the first row (y 0 to 78 of 852, with the camera cutout), gaps between icons, the band around Search (y 660 to 745), the edges, and whatever rows the owner leaves empty.

Rejected so far: edge-to-edge collage (busy, icons get lost), wood cabinet all over (heavy), plain color with wood behind the dock (safe, close, but not exciting), shelf of spines, four frames, turntable. Do not redo these.

Taste: cool, beautiful, tactile, not cringy, not a fake room. The owner likes album covers, vinyl, color that comes from the album. Covers stay whole, square, unaltered and never blurred if a cover is shown as a cover; colors, records, spines and light taken FROM albums are free to be abstract. The owner has said wallpapers should keep covers, but is open to rethinking. No logos, no words, no Spotify look.

Must hold: white app names readable everywhere; looks intended with 24 apps, with widgets, and with few apps; drawn by code from any set of albums, including pale, dark and ugly ones; clearly a sibling of the crate Lock Screen.

Material: covers cover0..7.webp (480 px), colored records rec0..7.webp (420 px, transparent), wood.webp in /home/claude/setlist-work/ideas/one-record/img/. Album colors: /home/claude/setlist-work/iphone/fixtures/crate.json (palette_oklab, ground_oklch).
Tool: `python3 /home/claude/workshop/home/show.py wallpaper.png out.png` puts your 1179x2556 wallpaper bare, under 24 apps, and under widgets, side by side. Look at it with Read and improve at least twice.
