# overlay: make the real overlay frames and demo output match the app screens in design/

## Context
Updraft is a macOS computer-use agent. `make demo` runs a dry run with a scripted fake model on a
sample desktop and saves marked frames (`runs/demo.png`, `runs/steps/step-NN.png`). The frames are
drawn by `src/updraft/overlay/render.py` (`render_marks`), called from `src/updraft/overlay/image.py`
(per step) and `src/updraft/cli/demo.py` (the whole plan). Target look: `design/png/*.png` (sources
`design/screens/*.html` and `app-screen.css`, written by `tools/design_screens.py`; tokens
`design/tokens.css`). Each design screen is one overlay frame. This part owns `src/updraft/overlay/`,
`src/updraft/cli/`, `src/updraft/types.py`, `src/updraft/shots/stage.py` and their tests.

## Tasks (keep to these)
1. Add `box: tuple[int, int, int, int] | None = None` (x, y, w, h) to `Action`. In `stage.py`, set
   `NEW_BTN = (WIN_X + 55, WIN_Y + TITLE_H + 12, 44, 34)` (an icon button, as in the backdrop PNG) and
   add `DEMO_BOXES` for "new_note", "note_body" and "send". Keep `DEMO_TARGETS`.
2. Make the demo plan 3 steps, because Notes is already open: click New Note button (box), type the
   note (box = the note body), click Send button (box), then done. Update the CLI and demo tests.
3. Draw each mark as `design/png/main.png` does. With a box: a rounded box 8 px outside it, rx 12.
   Without a box: a circle of radius 38 around the point. Stroke 4 px in the status colour over a
   9 px ink halo. A number badge (radius 15, status fill, ink number) sits on the top-left corner.
   Steps that already ran in live mode use the muted grey. Remove the label tag pills. Number marks
   by plan step, so the per-step frame for step 3 shows "3"; pass the step index from `image.py`.
4. Move the key to the bottom left as a card (`design/png/main.png`). Draw a status card at the
   bottom right (40 px from the right, 32 px from the bottom, at most 460 px wide): an icon, the
   title "Updraft · Dry run", "Updraft · Live" or "Updraft · Stopped", and the lines of
   `tools/design_screens.py` for that state. Pass the mode and state from the caller.
5. Use one name per status in the overlay and the demo output: "safe", "review", "blocked". Key
   lines: "Safe: runs without a question when live", "Review: waits for your yes", "Blocked: never
   runs". In `demo.py`, replace "Would pause for you at step N" with "Review at step N: waits for
   your yes". After "Saved runs/demo.png", print "Open it: open runs/demo.png (macOS) or xdg-open
   runs/demo.png (Linux)".
6. When a model key is missing, the CLI prints the error, then "Set the key, or use a local model:
   --model ollama:llama3.2-vision" and "Check setup: updraft doctor".
7. Update and add tests for 1 to 6. Keep all other tests green.

## Done when
- `runs/demo.png` looks like `design/png/main.png`: three box rings, the status card, the key.
- `runs/steps/step-03.png` shows the number 3 on the Send mark.
- `make demo` prints the open hint and uses the status names above.

## Check
`.venv/bin/python -m pytest -q`

## Do not touch
`design/`, `tools/`, `assets/`, `README.md`, `video/`, and the backdrop PNGs in `src/updraft/shots/`.
