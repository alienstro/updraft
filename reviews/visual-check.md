VISUAL CHECK: PASS

Run u3, after the safety and placement merges. Each image was opened and checked against the visual check of the ship-fast skill:
no element on the image edge, no text overflow, no missing glyphs, text 12 px or more at 800 px wide,
real icons, only the design tokens, and the GIF 720 px wide or more.

- assets/updraft-app-plan-dark.png — PASS. The real `make demo` frame: three box rings, the status card and the key.
- assets/updraft-app-confirm-dark.png — PASS. The real live confirm frame (`runs/states/confirm.png`): step 3 waits, the note shows the typed checklist, the card shows the policy reason.
- assets/updraft-readme-hero-dark.png — PASS. Box rings 1 to 3 match the app frames; the legend and the sample label do not touch.
- assets/updraft-readme-hero-light.png — PASS. Same layout in the light tokens.
- assets/updraft-feature-how-it-works.png — PASS. Six cards with real numbers; step 5 copy matches live mode.
- assets/updraft-feature-modes.png — PASS. One accent colour for the three tabs; the risky-mode copy matches the default-deny policy and fits its card.
- assets/updraft-feature-compare.png — PASS. The board has inner padding (detector clean); the bubble partly covers the buddy (known issue).
- assets/updraft-logo-dark.png and assets/updraft-logo-light.png — PASS.
- assets/updraft-hook-talk-small.gif — PASS. 720 px wide, 108 KB, frames 25 and 39 checked: the "Simulated run" label clears the dock and the rings, the typed note shows before Send.
- assets/updraft-launch.mp4 — PASS. Rendered with HyperFrames from the real step frames; frames at 11 s and 24.5 s checked; the frame swaps use `tl.set`, and a pixel scan of 4 s to 12 s shows no flicker.
- `impeccable detect --no-advisory tools/assets design` — 0 findings.
