# placement: no card hides a ring, and the live confirm frame shows the result of the earlier steps

## Context
Updraft draws rings, a status card and a key on a screenshot (`src/updraft/overlay/render.py`,
`card.py`). Today the rings are painted first, then the opaque card at a fixed top-right place
and the key at a fixed bottom-left place. A target under the card or the key gets a ring that
nobody can see. Also, `runs/states/confirm.png` (the live card at step 3) is drawn on the plain
sample desktop, so steps 1 and 2 look "done" over an empty note. The repo now has
`src/updraft/shots/backdrop-typed-{dark,light}.png`: the same sample desktop after steps 1 and 2
(the new note in the sidebar and the typed checklist). This part owns `src/updraft/overlay/`,
`src/updraft/shots/stage.py`, `src/updraft/cli/demo.py` and their tests.

## Tasks (8 at most)
1. In `draw_overlay`, compute the ring boxes (with the badge) before the card and the key.
2. Put the card in the first corner (top-right, top-left, bottom-right, bottom-left) whose area
   does not touch any ring box plus 24 px margin (scaled). Put the key in the first free corner
   that the card does not use, with the same rule.
3. If no corner is free for the card or the key, paint all rings again after the card and the
   key, so that every ring stays visible.
4. The demo sample desktop keeps its layout: the card stays top-right and the key bottom-left
   in all five state frames and in `runs/demo.png` (the rings do not touch those corners now).
5. In `stage.py`, let the stage frame take a backdrop variant. The live confirm frame
   (`runs/states/confirm.png`, the card at step 3 after steps 1 and 2 ran) uses
   `backdrop-typed-<theme>.png` when it exists, else the plain backdrop.
6. Tests: a target under the default card place moves the card to another corner; a ring that
   fills the screen gets painted after the card; the confirm state frame uses the typed backdrop.

## Done when
- No ring is ever hidden under the card or the key.
- `make demo` writes `runs/states/confirm.png` that shows the typed checklist in the note.

## Check
`.venv/bin/python -m pytest -q`

## Do not touch
`design/`, `tools/`, `assets/`, `README.md`, `video/`, `src/updraft/core/`,
`src/updraft/shots/*.png`.
