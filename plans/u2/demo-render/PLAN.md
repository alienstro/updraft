# demo-render: make the demo and the overlay look like the mock in design/png/demo.png
## Context
Updraft draws numbered rings and labels on a screenshot (`src/updraft/overlay/`) and has a fake
desktop for the offline demo (`src/updraft/shots/stage.py`, `render_desktop`). The look is poor:
labels overlap the UI, the fake desktop has hollow-square icons, and there is no colour key.
The target look is `design/png/demo.png` (source `design/screens/demo.html`, tokens
`design/tokens.css`). Real-font backdrops are already committed:
`src/updraft/shots/backdrop-dark.png` and `backdrop-light.png` (1440x900, same geometry as the
stage constants). Fonts are in `design/fonts/` (Inter). You own `src/updraft/overlay/`,
`src/updraft/shots/` and `tests/` for them. Pillow is the only runtime dependency: no Chromium.
## Tasks (8 at most)
1. `render_desktop` loads the matching `backdrop-<theme>.png` (package data, add it to
   `pyproject.toml` package-data only if needed, and keep the old drawing as the fallback if the
   file is missing). Output stays 1440x900 and scales as before.
2. Ship Inter in the package (copy the 4 Inter weights from `design/fonts/` into
   `src/updraft/overlay/fonts/`, convert to TTF is NOT needed: Pillow cannot read woff2, so use
   `fontTools` only in a one-off script and commit the TTFs; do not add runtime dependencies).
   Use Inter for overlay labels and the colour key.
3. Rings: 46 px, 3 px stroke, a faint 3 px white halo, a numbered badge at the top left. Colours
   from the tokens: safe `#1f9d6b`, review `#e08a00`, blocked `#d6403a`.
4. Tags: a pill with the dark fill `rgba(13,15,26,.92)`, the status colour as the border, the
   step number in the status colour, then the text. Place each tag in free space beside its
   ring so that it never covers the ring, another tag, or text of the UI. Try right, left, above,
   below in that order and use the first spot that is inside the image with a 16 px margin and
   overlaps no other tag or ring. Keep this a pure function in `overlay/layout.py`.
5. Draw a two-line colour key at the bottom left (Safe: runs on its own, Review: waits for your
   yes, Blocked: never runs) for the statuses that the image uses.
6. Update `make demo` output (`runs/demo.png`, `runs/steps/*`) through the same code.
7. Tests: the layout function never returns overlapping boxes for the 5 demo steps, tags stay
   inside the image, and the colours match the tokens.
## Done when
- `runs/demo.png` from `make demo` shows 4 rings with tags beside them, no overlap, the key, and
  the real-font backdrop. It looks like `design/png/demo.png`.
- `make test` passes.
## Check
`make test`
## Do not touch
`src/updraft/core`, `src/updraft/act`, `src/updraft/voice`, `src/updraft/cli`, `tools/`,
`README.md`, `design/`.

## Fix (round 1, from the reviewer; do these and nothing else)
- The dock in `shots/demo.png` shows text glyphs. The backdrops `src/updraft/shots/backdrop-dark.png` and `backdrop-light.png` in your worktree are OLD. The owner has already copied the new ones (real icons) into your worktree: do not overwrite or regenerate them.
- Tags must sit next to their rings as in `mocks/app-*`/`design/png/demo.png`: tag 2 to the right of its ring, tag 1 above its ring (not left of the dock), tag 4 left of its ring in the empty header row. Follow the plan order right, left, above, below with the first valid spot. Remove the 24 px outward stepping and the `is_busy` heuristic unless a test needs it. If you keep any extra rule, say why in RESULT.md.
- Fallback in `layout.py`: when no spot is valid, return the least-overlapping candidate; never add an overlapping tag to `taken` silently. Add a test for the fallback.
- Tests: compute tag sizes from the real Inter fonts, run the real `render_marks` output through the layout for all demo steps, assert tags do not overlap the key box, and check pixels for the key and rings.
- Restore the tolerance 10 in `tests/overlay/test_overlay.py:106` by compositing the expected colour over the background.
- Notes: remove unused `mark_text`, name the `235` alpha constant, add the missing blank line in `render.py`.
