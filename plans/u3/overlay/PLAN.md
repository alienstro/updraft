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
1. Add `box: tuple[int, int, int, int] | None = None` (x, y, w, h) to `Action`. In `stage.py`, match
   the backdrop PNGs (`tools/backdrop/desktop.html`): `WIN_X = 40`, `WIN_H = 520`, and the boxes in
   `BOX` of `tools/design_screens.py` (New Note icon button 191,163,46,37; note body 321,217,621,395;
   Send 845,163,103,37). Add `DEMO_BOXES` and derive `DEMO_TARGETS` from their centres.
2. Make the demo plan 3 steps, because Notes is already open: click New Note button (box), type the
   note (box = the note body), click Send button (box), then done. Update the CLI and demo tests.
3. Draw each mark as `design/png/main.png` does. With a box: a rounded box 8 px outside it, rx 12.
   Without a box: a circle of radius 38 around the point. Stroke 4 px in the status colour over a
   9 px halo (ink in dark, white in light). A number badge (radius 18, status fill, ink number)
   sits on the top-left corner of the ring.
   Steps that already ran in live mode use the muted grey. Remove the label tag pills. Number marks
   by plan step, so the per-step frame for step 3 shows "3"; pass the step index from `image.py`.
4. Move the key to the bottom left as a card, and draw the status card at the top right (40 px
   from the right, top 110, 400 px wide), as `design/png/*.png` show: an icon, the title, the task,
   the numbered step list and the hint lines of `tools/design_screens.py` for that state. The card
   border is the ink line colour; only the icon has the state colour. Text is 22 px or more. Pass the mode, the task and the state from the caller.
5. Use one name per status in the overlay and the demo output: "safe", "review", "blocked". Key
   lines: "Safe: low risk", "Review: always waits for your yes", "Blocked: never runs". In `demo.py`, replace "Would pause for you at step N" with "Review at step N: waits for
   your yes". After "Saved runs/demo.png", print "Open it: open runs/demo.png (macOS) or xdg-open
   runs/demo.png (Linux)".
6. When a model key is missing, the CLI prints the error, then "Set the key, or use a local model:
   --model ollama:llava" and "Check setup: updraft doctor".
7. Update and add tests for 1 to 6. Keep all other tests green.

## Done when
- `runs/demo.png` looks like `design/png/main.png`: three box rings, the status card, the key.
- `runs/steps/step-03.png` shows the number 3 on the Send mark.
- `make demo` prints the open hint and uses the status names above.

## Check
`.venv/bin/python -m pytest -q`

## Do not touch
`design/`, `tools/`, `assets/`, `README.md`, `video/`, and the backdrop PNGs in `src/updraft/shots/`.

## Fix
1. `overlay/macos.py`: keep the overlay out of the model's screenshots. Set
   `window.setSharingType_(AppKit.NSWindowSharingNone)` on the overlay window, so screen capture
   skips it. Add a test that checks the call (mock AppKit).
2. `overlay/macos.py`: draw rings only for the current step. Keep earlier steps in the card list
   only, because old rings mark the wrong place once the screen changes.
3. Give the DONE state its own title ("Done: N steps ran"), not "Live: step N runs".
4. Pass the current task to the overlay, so a task that the user changes mid-run shows on the card.
5. The `n` answer stops the run (`agent.py`), so the hint is "n stop", not "n skip".
6. `test_each_state_draws_a_card`: assert the title and the hint text of each state, not one pixel.

## Fix 2
1. Live mode: after the user answers `y`, redraw at once: clear the ring of the step that ran and
   show the `busy` card ("planning step N+1") while the model works. Show `empty` before the task.
2. Hold the final card (DONE, BLOCKED, error) on screen for 3 seconds before the process exits.
3. `ImageOverlay` keeps a history as `MacOverlay` does: each per-step frame lists the earlier steps
   in muted grey above the current one, as `design/png/confirm.png` shows.
4. `make demo` also saves one frame per state with the sample data to `runs/states/`: `main.png`,
   `empty.png`, `busy.png`, `error.png` and `confirm.png` (live confirm at step 3, steps 1 and 2
   done). Use the same renderer as the live overlay. Add a test that the five files exist.
