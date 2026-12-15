# assets: make every README image from an HTML page with the design tokens
## Context
`tools/make_assets.py` draws the README images with Pillow: hollow-square icons, flat boxes.
Replace it with HTML/CSS pages rendered by headless Chromium (Playwright) at 2x. Tokens:
`design/tokens.css`, fonts `design/fonts/`, the reference screen `design/screens/demo.html`
and its render `design/png/demo.png`. Use Lucide icons inline as SVG (hand-copy the paths you
need into `tools/assets/icons.svg`; never use a text glyph or an emoji as an icon). Playwright
is a dev tool only: add it to an optional extra `assets` in `pyproject.toml`; the product and
`make test` must not need it. You own `tools/`, `assets/`, the `assets` target of `Makefile`
and the image links in `README.md`. Chromium may not run inside your sandbox: write the code
and tests that do not need it, and say in RESULT.md that the host must render and check.
## Tasks (8 at most)
1. `tools/assets/` pages, one per image, all importing `../../design/tokens.css`:
   `logo.html` (dark and light via `data-theme`), `hero.html`, `how-it-works.html`,
   `modes.html`, `compare.html`.
2. Hero: headline "Tell your Mac what to do. See every click first.", the three-step status
   pills, and the demo screen on the right (embed `src/updraft/shots/backdrop-dark.png` with
   the rings drawn in HTML like `design/screens/demo.html`).
3. How it works: 6 steps in two rows of 3 so no box touches the edge (the current one is
   clipped), the loop arrow, and the "always on: you win" strip.
4. Rules for every page: a 64 px margin, text at least 14 px at 1600 px wide, one accent colour,
   status colours only for the safe/review/blocked meaning, no emoji.
5. `tools/render_assets.py --out assets`: starts Playwright, renders each page at
   `deviceScaleFactor 2` to the file names in `README.md` (`updraft-logo-light.png`,
   `updraft-logo-dark.png`, `updraft-readme-hero-light.png`, `updraft-readme-hero-dark.png`,
   `updraft-feature-how-it-works.png`, `updraft-feature-modes.png`,
   `updraft-feature-compare.png`), then writes the 16-frame hook GIF frames to `runs/gif/`.
   Keep the existing app-screen files from `updraft shot` as they are.
6. `make assets` calls the new script, then ffmpeg for the GIF as it does today.
7. A unit test that does not need Chromium: every page file exists, links only `design/` and
   local files, and every image path in `README.md` is produced by the script.
## Done when
- Each README image path is produced by `make assets` and the pages exist.
- `make test` passes without Playwright.
## Check
`make test`
## Do not touch
`src/updraft/`, `design/`, `plans/`, `docs/`.

## Fix (round 1, from the reviewer; do these and nothing else)
- `how-it-works.html`: draw a real SVG loop arrow from step 6 back to step 2 and a wrap connector from step 3 down to step 4. Size the boxes to their content (no half-empty boxes) and close the dead gap above the "Always on" strip.
- `hero.html`: move the rings to the button edge and the icon side exactly as in `design/screens/demo.html` so they do not cover "New Note" or the Notes icon. Make the embedded demo screen wider (at least 760 px) so its text is 12 px or more, or crop to the Notes window.
- The light backdrop sidebar text is unreadable in `backdrop-light.png`. The owner is replacing the backdrops in your worktree with new ones (already copied): re-check the light hero against them and do not edit the backdrops.
- `modes.html` and `compare.html`: remove `min-height: 520px` or fill the 900 px height on purpose; no half-empty cards.
- `gif.html`/`render_assets.py`: hold the review and stop frames with repeated frames so the hook GIF runs about 4 s, not 1.6 s. Wait for fonts with `page.wait_for_function("document.fonts.status==='loaded'")` and wait for `img.decode()` of the backdrop before each screenshot.
- Tests: assert the hero headline and the 6 steps are in the pages, and the GIF frame count.
- Use tokens for `#fff` and the ring halo; `.env.example` must not be modified (revert it if the sandbox changed it).
