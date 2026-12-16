VISUAL CHECK: PASS

Run u4 (Quiet desk look). I opened each image and checked it against the visual check of the ship-fast skill: a 64 px margin, no text overflow, no missing glyphs, text of 12 px or more at 800 px wide, real icons, one accent colour, and a GIF of 720 px or more with no cut label. `impeccable detect --no-advisory tools/assets design` reports 0 findings.

- assets/updraft-readme-hero-dark.png: PASS. Serif headline, real confirm frame with the whole card; the tag "Real app frame · sample desktop, fake data" sits under the frame, so it covers nothing. The crop cuts editor text at its left edge on purpose.
- assets/updraft-readme-hero-light.png: PASS. Same layout on the light background; the frame stays dark, as the app frame is dark.
- assets/updraft-feature-how-it-works.png: PASS. Six neutral steps (the status colours stay on rings only); the stop box shows Esc keycaps.
- assets/updraft-feature-modes.png: PASS. Three cards with full commands in code chips; the third wraps inside its chip.
- assets/updraft-feature-compare.png: PASS. Clean table; the note says the column is a general category, not a product.
- assets/updraft-logo-dark.png and assets/updraft-logo-light.png: PASS. Wind icon in the accent colour and the serif name.
- assets/updraft-logo-card.png: PASS. The same logo on a charcoal background; the README uses it, so it reads on light and dark pages without a <picture> tag.
- assets/updraft-app-plan-dark.png and assets/updraft-app-confirm-dark.png: PASS. Real `make demo` frames.
- assets/updraft-hook-talk-small.gif (960 px wide, 142 KB): PASS. Frame f-044 shows the whole confirm frame; the bar title and the "fake data" label are not cut.
- assets/updraft-launch.mp4: PASS. Frames at 2 s, 7 s, 11 s, 18 s and 24.5 s show no flicker, no cut text and no old buddy art.
