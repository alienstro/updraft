# overlay: make the real overlay and demo output match the app screens in design/

## Context
Updraft is a macOS computer-use agent. `make demo` runs a dry run with a scripted fake model on a
sample desktop and saves marked frames (`runs/demo.png`, `runs/steps/step-NN.png`). The frames are
drawn by `src/updraft/overlay/render.py` (`render_marks`), called from `src/updraft/overlay/image.py`
(per step) and `src/updraft/cli/demo.py` (the whole plan). Target look: `design/png/main.png` and
`design/png/confirm.png` (sources `design/screens/*.html`, tokens `design/tokens.css`). This part
owns `src/updraft/overlay/`, `src/updraft/cli/demo.py` and their tests under `tests/`.

## Tasks (keep to these)
1. Draw each mark as `design/png/main.png` does: a ring around the target (a rounded box 4 px
   outside a button, or a circle around a dock icon), 4 px in the status colour over a 9 px ink
   halo, and a 32 px number badge on the ring's top-left edge. Done steps use the muted grey.
   Draw no label pill on the screen and remove the old tag pills; the terminal lists each step.
   A per-step frame for step 4 must show "4", not "1".
   Give `render_marks` an optional start number or per-decision numbers, and pass the step index
   from `image.py`.
2. Draw a status pill at the top right of each frame, 64 px from the right edge and 48 px from the
   top, with the dark ink fill and an outline in the accent blue (#3d7bff). Text: "Dry run: nothing
   is clicked" in dry run. In live mode at a review step: "Live · step N waits for your yes", with
   an orange (review colour) outline. Pass the mode from the agent or the caller.
3. Use one name per status everywhere in the overlay and the demo output: "safe", "review",
   "blocked". Key lines: "Safe: runs without a question when live",
   "Review: waits for your yes", "Blocked: never runs". In `demo.py`, replace "Would pause for you
   at step N" with "Review at step N: waits for your yes".
4. At the end of `demo.py`, after "Saved runs/demo.png", print one line that tells how to open it:
   "Open it: open runs/demo.png (macOS) or xdg-open runs/demo.png (Linux)".
5. Update and add tests for 1 to 4. Keep all existing tests green.

## Done when
- `runs/steps/step-04.png` shows the number 4 on the Send mark.
- Each frame has the status pill, inside the frame, not over a mark.
- `make demo` prints the open hint and uses the status names above.

## Check
`.venv/bin/python -m pytest -q`

## Do not touch
`design/`, `tools/`, `assets/`, `README.md`, `video/`, `src/updraft/shots/`.
