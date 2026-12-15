# overlay: draw a ring where the agent will act, on images and on the live screen

## Context
Updraft is an open-source macOS computer-use agent that works with any model. Before it acts,
it shows a ring on the screen where it will click, with a step number and a short label, in a
color that shows the risk. Dry run is the default and saves these marked frames as images.
Read `docs/CONTRACT.md` first, then `src/updraft/types.py`, `src/updraft/interfaces.py` and
`src/updraft/imaging.py`. These files are fixed: do not edit them.
This part owns `src/updraft/overlay/` and `tests/overlay/`. It exports from
`src/updraft/overlay/__init__.py`: `render_marks`, `ImageOverlay`, `NullOverlay`,
`make_live_overlay`, with the signatures in `docs/CONTRACT.md`. Do not import other parts.
Put every macOS call in `src/updraft/overlay/macos.py`, import pyobjc lazily, and mark each
live class or function with `# MAC-LIVE: checked by hand on a Mac`.
Use only Pillow's built-in drawing and `ImageFont.load_default(size=...)` (no font files).
No brand names of other products in any drawing.
Setup: `python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'`.

## Tasks (8 at most)
1. `overlay/style.py` — the palette per theme (dark and light): accent for SAFE (a calm blue),
   amber for REVIEW, red for BLOCKED, label pill fill and text colors.
2. `overlay/render.py` — `render_marks(frame, decisions, theme)`: for each decision whose action
   has a target, draw an anti-aliased ring (draw at 4x and downscale, or use a supersampled
   layer) with an outer soft halo, a filled numbered badge, and a label pill next to the ring
   with "<n> · <kind> · <label>" that stays inside the frame. Actions without a target (TYPE,
   KEY, OPEN_APP, DONE) get a pill in the top-right corner instead. REVIEW marks add the word
   "Review". Returns a new RGB image the size of the frame; the frame is not changed.
3. `overlay/image.py` — `ImageOverlay(out_dir)`: `show()` writes `step-01.png`, `step-02.png`,
   ... (creating the folder) and sets `last_path`; `clear()` does nothing. `NullOverlay`.
4. `overlay/macos.py` (MAC-LIVE) — `MacOverlay`: a borderless, transparent, click-through
   `NSWindow` at the screen-saver level on the main screen that draws the same rings with
   `NSBezierPath`, updated on the main thread; `clear()` hides it. `make_live_overlay()` returns
   it on macOS and raises `RuntimeError` with a plain message elsewhere.
5. Tests in `tests/overlay/`: the output size equals the frame; the pixel at the ring radius
   around a target has the risk color (sample a few points, allow a tolerance), and a pixel far
   from any target is unchanged; label pills stay inside the frame for a target at each corner;
   no-target actions draw the corner pill; ImageOverlay writes numbered files; the input frame
   bytes are unchanged; `make_live_overlay` raises on Linux.

## Done when
- Done list 2 (overlay side): a sample screen gets a clear ring where the agent would click.
- Done list 5: `tests/overlay` passes offline.

## Check
`.venv/bin/python -m pytest tests/overlay -q`

## Do not touch
`src/updraft/core/`, `src/updraft/act/`, `src/updraft/voice/`, `src/updraft/cli/`,
`src/updraft/shots/`, `tests/` outside `tests/overlay/`, `Makefile`, `scripts/`, `.github/`,
`pyproject.toml`, `src/updraft/types.py`, `src/updraft/interfaces.py`, `src/updraft/imaging.py`.

## Fix
The existing files are your earlier work; keep them and fix these review FAIL points:
- `overlay/macos.py` — targets are pixels of the captured frame; the window uses points.
  Scale each target by `screen width in points / frame.width` (and the same for height). Put
  the mapping in a pure function (such as `layout.py: to_screen_points(...)`, Linux-testable)
  and test it with a 2x frame.
- `overlay/macos.py` — draw the same marks as `render.py`: halo, ring, numbered badge, rounded
  label pill, the "Review" word, and the top-right corner pill for actions without a target.
  Share the geometry (pill box, corner stack) with `render.py` through a pure helper, so both
  use one layout.
- `overlay/macos.py` — the CLI calls `show()` from the agent loop on the main thread with no
  Cocoa run loop running. On first use, call `NSApplication.sharedApplication()` with the
  accessory activation policy; in `show()` and `clear()` draw on the calling thread and pump
  the run loop briefly (`NSRunLoop.currentRunLoop().runUntilDate_` about 0.05 s) so the window
  paints. If called off the main thread, raise `RuntimeError` with a plain message. Document
  this in the class docstring.
- `render.py` — fill the halo layer with the ring color at alpha 0 before the blur; use
  `round(off / SS)` for the badge text center; when corner pills would run past the frame,
  draw a final "+N more" pill instead of dropping them silently.
- Tests: check rendered pill pixels stay inside the frame for corner targets, and that the
  corner pill area has the pill fill color over several pixels.
