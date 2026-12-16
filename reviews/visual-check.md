VISUAL CHECK: PASS

Run u3, after the overlay merge. Each image was opened and checked against the visual check of the ship-fast skill:
no element on the image edge, no text overflow, no missing glyphs, text 12 px or more at 800 px wide,
real icons, only the design tokens, and the GIF 720 px wide or more.

- assets/updraft-app-plan-dark.png — PASS. The real `make demo` frame: three box rings, the status card and the key.
- assets/updraft-app-confirm-dark.png — PASS. The real live confirm frame (`runs/states/confirm.png`): step 3 waits, steps 1 and 2 done.
- assets/updraft-readme-hero-dark.png — PASS. Box rings 1 to 3 match the app frames; the legend and the sample label do not touch.
- assets/updraft-readme-hero-light.png — PASS. Same layout in the light tokens.
- assets/updraft-feature-how-it-works.png — PASS. Six cards with real numbers; step 5 copy matches live mode.
- assets/updraft-feature-modes.png — PASS. One accent colour for the three tabs; the risky-mode copy has no "always".
- assets/updraft-feature-compare.png — PASS. The board has inner padding (detector clean); the bubble partly covers the buddy (known issue).
- assets/updraft-logo-dark.png and assets/updraft-logo-light.png — PASS.
- assets/updraft-hook-talk-small.gif — PASS. 720 px wide, 104 KB, frames 6, 7, 11 and 15 checked: box rings, no cut labels.
- assets/updraft-launch.mp4 — PASS. Rendered with HyperFrames from the real step frames; frames at 10.5 s and 24.5 s checked.
- `impeccable detect --no-advisory tools/assets design` — 0 findings.
