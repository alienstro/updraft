OPEN CRITICAL/HIGH: 0

Run u3. Tool: impeccable `critique` (Assessment A by an agent, Assessment B by `impeccable detect`: 0 findings). First run: 0 P0 and 3 P1 findings (F1 to F3), and 18 P2 and P3 findings.
The fixes are in the u3 safety and placement parts and in the launch assets. A second run checked each earlier Critical and High finding again.

## Second run

F1 FIXED — src/updraft/overlay/layout.py:27-37 gives the card and the key a corner order (CARD_CORNERS, KEY_CORNERS). paint_card and paint_key take avoid=rings (render.py:91-93). render.py:94-95 paints the rings again on top when no corner is free. In the fresh demo.png and in assets/updraft-app-plan-dark.png, the card (top right) and the key (bottom left) touch no ring.
F2 FIXED — assets/updraft-app-confirm-dark.png shows the typed checklist in the note, the new "Team checklist / Now" item, steps 1-2 done, step 3 Send in review with the policy reason. README.md:86-89 caption and README.md:95 alt text match the image. The asset is pixel-identical to a fresh `demo` states/confirm.png.
F3 FIXED — runs/gif/f-000.png, f-025.png and f-039.png each show "Simulated run · sample desktop, fake data" at the bottom right. f-025.png shows the typed checklist in the note before the Send prompt. The shipped GIF assets/updraft-hook-talk-small.gif (40 frames, middle frame checked) also has the label and the typed note.

Minor notes
- runs/gif/ is git-ignored. The shipped GIF is the only committed proof, and it has the label (commit d7fd872).
- The mascot in f-025 sits on the top-right edge of the step 2 ring and near the Send ring. It does not hide a number badge. This is cosmetic.
- The GIF alt text (README.md:19) does not say "simulated run".

## First run

# Updraft critique: Assessment A (design review)

Method: design review only, from images and source. The detector did not run (Assessment B does it).
Branch: `ship/u3`. Context: PRODUCT.md, DESIGN.md, design/tokens.css, .impeccable/design-full.md.
Known limits not reported: no live macOS run, Inter in the real overlay, "n skip" in the mocks.

## Design specificity verdict

Specific. The numbered status rings, the status card, the cursor buddy and the "It points. You say yes." line come from this product. An unrelated product could not use them unchanged. The launch images have a clear, playful world. The real overlay is plainer than the mocks, but it keeps the ring language.

## Heuristic scores

| # | Heuristic | Score | Next point |
|---|---|---|---|
| 1 | Visibility of system status | 3 | F1, F2 -> 4 |
| 2 | Match with the real world | 3 | F8, F18 -> 4 |
| 3 | User control and freedom | 3 | F7 -> 4 |
| 4 | Consistency and standards | 2 | F8, F6, F17, F15 -> 3 |
| 5 | Error prevention | 3 | F1 -> 4 |
| 6 | Recognition, not recall | 3 | F6, F7 -> 4 |
| 7 | Flexibility and efficiency | 3 | F19 -> 4 |
| 8 | Aesthetic and minimal design | 3 | F12, F13, F14 -> 4 |
| 9 | Error recognition and recovery | 3 | F6 -> 4 |
| 10 | Help and documentation | 3 | F2, F9 -> 4 |
| **Total** | | **29/40** | Good |

## Cognitive load

Failures: 2 of 8 (moderate).
- Visual hierarchy: in the real card, commands, keys and prose have the same face and weight (F6, F7).
- Working memory: the confirm card says "Answer in the terminal", so the user must move between the screen and the terminal. This is a product decision. The keys must be very clear at that point (F7).
No decision point shows more than four options.

## Emotional journey

- Peak: the hero and the GIF. "It points. You say yes." lands in seconds.
- Valley: the reader then sees a confirm screenshot that says steps 1 and 2 are done on a screen where nothing changed (F2). The GIF asks "Send it to the team?" over an empty note (F3). A careful developer starts to doubt the preview.
- End: the compare image ends on a half-hidden buddy (F13). The end of the page is weaker than its start.
- High-stakes moment (the confirm step): the real card gives the keys as plain text (F7).

## Strengths

1. One status language everywhere: green, orange and red rings mean the same in the overlay, the hero, the GIF and the legend.
2. Each overlay state tells the user how to take back control ("Esc Esc, or a mouse move, takes back control.").
3. The real `make demo` frames follow the approved mock layout closely: card top right, key bottom left, ring badges on the top-left corner of each target.

## Findings

### F1. P1. Overlay: the card and the key can hide a ring
- Heuristic: 1 Visibility of system status, 5 Error prevention.
- Location: `src/updraft/overlay/render.py` `draw_overlay`; `src/updraft/overlay/card.py` `paint_card`, `key_box`.
- Problem: `draw_overlay` paints the rings first, then the opaque card at a fixed top-right position, then the key at a fixed bottom-left position. On a real desktop, a target under these areas (a toolbar button at the top right of a full-screen window, a Dock-side button at the bottom left) gets a ring that the card covers. This breaks Product Principle 1, "the plan is visible before the mouse moves".
- Fix: compute the ring boxes first. Place the card in the first corner (top right, top left, bottom right, bottom left) whose box does not intersect a ring box plus 24 px. Do the same for the key. If no corner is free, draw the rings after the card and the key. Add a test with a target under the default card box.

### F2. P1. README confirm screenshot: the screen contradicts the card
- Heuristic: 1 Visibility of system status, 10 Help and documentation.
- Location: `assets/updraft-app-confirm-dark.png` (same bytes as `runs/states/confirm.png`); README "Screenshots" section.
- Problem: the card says "Live: step 3 waits", with steps 1 and 2 done. The screen shows no new note and an empty field ("Click here and start typing"). So the frame shows an agent about to send an empty note. The approved mock shows the new "Team checklist / Now" note and the typed text. The README caption also says "Real output of `make demo` ... Nothing was clicked", but the alt text says "In a live run ... Steps 1 and 2 are done".
- Fix: in the demo, render the confirm state on a backdrop variant that shows the result of steps 1 and 2: the new note at the top of the sidebar and the checklist text in the field, as in `design/png/confirm.png`. Change the caption to: "Frames from `make demo` on the sample desktop (fake data). The second frame simulates a live run. Nothing was clicked."

### F3. P1. Hook GIF: no sample label, and it shows a live run that has no recording
- Heuristic: 1 Visibility of system status, 2 Match with the real world.
- Location: `assets/updraft-hook-talk-small.gif` (first image in the README and the launch-post hook); source `tools/assets/gif.html`; frame `runs/gif/f-020.png`.
- Problem: no frame has "Sample desktop, fake data". `gif.html` has no sample label. The GIF shows a live run (wait for yes, Esc Esc stop), but PRODUCT.md says that no live-run recording exists. On X or Hacker News the GIF travels without the README caption, so a visitor can take it as a real recording. This breaks Product Principle 4 and the DESIGN.md rule "label every sample screen". Frame f-020 also asks "Send it to the team?" over an empty note field.
- Fix: add a fixed chip in `gif.html` on every frame, bottom-left above the Dock: "Simulated run · sample desktop, fake data" (label type, 18 px at 720 px output, full-contrast text). After step 2, show the typed checklist in the note field.

### F4. P2. Hero images and GIF: they draw a buddy and speech bubble that the app does not draw
- Heuristic: 2 Match with the real world, 4 Consistency.
- Location: `assets/updraft-readme-hero-dark.png`, `assets/updraft-readme-hero-light.png`, the hook GIF.
- Problem: the buddy cursor and the Gaegu speech bubble appear inside the Notes window, next to real rings. The real overlay (`src/updraft/overlay/`) has no buddy and no bubble. It shows rings, a status card and a key. A developer who runs `make demo` gets a different picture. DESIGN.md says "Don't draw a screen that the app does not have."
- Fix: keep the buddy as a mascot outside the window frame (for example at the frame's lower-right edge, pointing in). Inside the frame, show the real status card from `runs/states/main.png`. Or add "Illustration" to the existing "Sample desktop, fake data" note.

### F5. P2. Real overlay frames: no sample label
- Heuristic: 2 Match with the real world.
- Location: `runs/demo.png`, `runs/states/*.png`, `assets/updraft-app-plan-dark.png` (same bytes as `runs/demo.png`).
- Problem: all five approved mocks have the "Sample desktop, fake data" sticker. The real frames have none. The README caption covers the README, but `runs/demo.png` and the asset are shared alone too.
- Fix: draw the sticker in the stage, not in the overlay: `src/updraft/shots/stage.py` `render_desktop`, at the mock position (40, 44), sticker style from DESIGN.md. A live run on a real desktop then stays unlabelled, which is correct.

### F6. P2. Real card: commands look like prose
- Heuristic: 4 Consistency, 6 Recognition, 9 Error recovery.
- Location: `src/updraft/overlay/card.py` `hints_for`, `text_block`; frames `runs/states/empty.png`, `error.png`, `main.png`.
- Problem: `updraft run`, `--live`, `--confirm risky`, `--model ollama:llava` and `updraft doctor` use the same Inter weight and muted colour as the prose. The error recovery command does not stand out from the error text. The mocks set them in mono, bold, full colour.
- Fix: put JetBrains Mono 500 (OFL) in `src/updraft/overlay/fonts/`. Mark code spans in the hint strings (for example with backticks). Paint the spans in mono with the full foreground colour, not `fg-muted`. If you keep Inter only, paint the spans at weight 700 in the full foreground colour.

### F7. P2. Real confirm card: the answer keys are plain text
- Heuristic: 3 User control, 6 Recognition.
- Location: `runs/states/confirm.png`, `assets/updraft-app-confirm-dark.png`; `card.py` confirm hints.
- Problem: "y run · n stop" and "Esc Esc stop" are plain muted text. At the highest-stakes moment, the single letters `y` and `n` mix into the words. The mock draws keycaps.
- Fix: draw a keycap for each key: 2 px outline in the foreground colour, 6 px radius, 6 px side padding, key letter at weight 700. Put `y run` and `n stop` on one line and `Esc Esc stop` on the next.

### F8. P2. Two definitions of `--confirm risky`
- Heuristic: 4 Consistency, 2 Match with the real world.
- Location: empty-state card ("--confirm risky asks only for review steps"); `assets/updraft-feature-modes.png` and README ("pauses for each step that it sees as a send, delete, buy or post").
- Problem: one surface says "review steps", the others say "send, delete, buy or post". The reader cannot tell if they are the same set.
- Fix: use one sentence in all places, for example "--confirm risky asks only for orange (review) steps, such as send, delete, buy or post."

### F9. P2. README: the hero image is in the wrong place
- Heuristic: 10 Help and documentation, 8 Aesthetic design.
- Location: README.md line 69, under `## Features`.
- Problem: the hero has its own logo, headline and "Try it: make demo" sticker. It comes after the top logo, after "Try it in 60 seconds" and after "How it works". So the logo appears twice, and the call to action comes after the commands.
- Fix: move the hero `<picture>` to directly after the tagline, above or in place of the GIF. Or render a Features variant without the logo and sticker.

### F10. P2. Logos have an opaque background
- Heuristic: 8 Aesthetic design.
- Location: `assets/updraft-logo-dark.png`, `assets/updraft-logo-light.png` (8-bit RGB, no alpha).
- Problem: on the GitHub dark theme (#0d1117) the logo shows as a navy box. On the light theme (#ffffff) it shows as a cream box. The README title then looks like a pasted card.
- Fix: render both logos with a transparent background (for example `omit_background=True` in the screenshot call of `tools/render_assets.py`) and save as RGBA.

### F11. P2. Launch images: text too small at README width
- Heuristic: 8 Aesthetic design (accessibility).
- Location: `updraft-feature-how-it-works.png`, `updraft-readme-hero-*.png`, `updraft-feature-modes.png` (3200 px wide, shown at about 830 px, a scale of about 0.26).
- Problem: at README width, the how-it-works card body is about 11 px, the "You can stop it" bar text about 10 px, and the hero "Sample desktop, fake data" note about 8 px in muted colour. The sample label is the honesty label, and it is the smallest text.
- Fix: set body text to 56 px or more in the 3200 px source (14 px or more when shown). Set the sample note to 48 px or more in the full foreground colour. Check each image at 830 px before export.

### F12. P2. Hero: the Notes window is cut at the left edge
- Heuristic: 8 Aesthetic design.
- Location: both hero images, left edge of the window frame.
- Problem: the frame cuts the red traffic light in half, and the sidebar text touches the frame. It looks like a crop mistake.
- Fix: move the crop 60 px left (in source pixels) so that the whole window and a 24 px margin show.

### F13. P2. Compare image: the speech bubble hides the buddy
- Heuristic: 8 Aesthetic design.
- Location: `assets/updraft-feature-compare.png`, bottom right.
- Problem: only the tail of the cursor shows below the bubble. The bubble also covers the bottom-right corner of the table border. It looks like a layout bug.
- Fix: put the buddy to the right of the bubble, with its tip on the "Your keys, no telemetry" row. Turn the bubble tail 45 degrees toward the buddy. Keep 24 px between the bubble and the table border.

### F14. P2. GIF frame f-020: tip and tail do not point at their targets
- Heuristic: 8 Aesthetic design.
- Location: `runs/gif/f-020.png`; `tools/assets/gif.html` frame data.
- Problem: the buddy tip sits on the corner between ring 2 and ring 3, not on the Send button. The bubble tail points right into the empty note field, not at the buddy. DESIGN.md says "put the buddy's tip exactly on the thing it points at."
- Fix: set the frame `tip` to the center of the Send button (anchor at (12, 8) of `buddy.svg`). Put the bubble to the left of the buddy, with the tail toward it.

### F15. P2. Modes image: the third command is not complete
- Heuristic: 4 Consistency.
- Location: `assets/updraft-feature-modes.png`, third card.
- Problem: the first two cards show a full command (`updraft run "..."`, `updraft run --live "..."`). The third shows only `--live --confirm risky`, which the user cannot copy and run.
- Fix: show `updraft run --live --confirm risky "..."`. Let the code box wrap to two lines, or reduce the mono size in all three boxes.

### F16. P3. Feature images and screenshots are dark only
- Heuristic: 4 Consistency.
- Location: README lines 47, 86, 88, 130, 173.
- Problem: the logo and the hero switch theme with `<picture>`. The other images do not. On the GitHub light theme, they show as large dark blocks between light content.
- Fix: render light variants with the light tokens and wrap each image in `<picture>`, as for the hero.

### F17. P3. Speech font outside speech bubbles
- Heuristic: 4 Consistency.
- Location: how-it-works ("...then I look again, until the task is done"); modes card quotes ("Dry run: I point, you watch." and others).
- Problem: DESIGN.md says "Don't use the speech font outside speech bubbles."
- Fix: put these lines in speech bubbles from the buddy, or set them in Nunito 700.

### F18. P3. The word "always" in safety copy
- Heuristic: 2 Match with the real world.
- Location: overlay key "Review: always waits for your yes" (all frames); README "You win, always."
- Problem: DESIGN.md forbids "always" in safety claims. In a dry run, a review step does not wait, because nothing runs.
- Fix: key: "Review: waits for your yes in a live run". README: "You stay in control."

### F19. P3. Busy card does not name the model
- Heuristic: 7 Flexibility, 1 Visibility.
- Location: `card.py` line 179 ("Asking the model for step {number}…"); `runs/states/busy.png`.
- Problem: the mock names the model ("Asking anthropic:claude-sonnet-5-5 for step 2…"). For a bring-your-own-model product, the model name confirms which backend and which keys are in use.
- Fix: pass the model spec to `hints_for` and show it, cut to the card width with an ellipsis.

### F20. P3. Compare image: dots without meaning, and a footer that points to itself
- Heuristic: 8 Aesthetic design.
- Location: `assets/updraft-feature-compare.png`.
- Problem: each Updraft cell has the same blue dot, also "macOS 14+", which is a limit. The footer says "See the README for details", but the image is in the README.
- Fix: remove the dots, or keep them only on rows where Updraft is better. Change the footer to "General categories, not a specific product."

### F21. P3. Error card uses the blocked red
- Heuristic: 4 Consistency.
- Location: `runs/states/error.png` icon.
- Problem: the One Meaning Rule keeps red for "never runs". The error icon uses the same red for "stopped: setup problem".
- Fix: draw the error icon in the foreground colour or Buddy Blue. Keep red for blocked rings only.

## Persona red flags

- Jordan (first-timer, README): sees "Steps 1 and 2 are done" over an empty note (F2). Asks "did it work or not?"
- Riley (stress tester): moves a target window to the top right. The card covers the ring (F1). Finds the empty-note "Send it to the team?" frame (F3) and posts it as proof that the preview is fake.
- Casey (mobile, launch post): sees the GIF on X with no README caption. Nothing says "sample" or "simulated" (F3). The 3200 px images show 8 to 11 px text on a phone (F11).
- Sam (accessibility): the honesty label is the smallest, lowest-contrast text in the hero (F11). The confirm keys rely on reading plain text (F7).
- Alex (power user): wants to copy the risky-mode command from the image and cannot (F15). Wants to see which model is running (F19).
- Project persona "Dev Dana", a developer who checks the safety model before `--live` (from PRODUCT.md Users): compares the hero with the `make demo` output and finds no buddy (F4). Reads two different meanings of `--confirm risky` (F8). Each gap lowers trust before the first live run.

## Provocative questions

1. If the card must never hide a ring, should the card move, or should it fold to a small pill while a ring is near it?
2. Is the buddy a product feature or only a launch mascot? If only a mascot, should it ever appear inside a screen frame?
3. Should the confirm prompt be on the screen at all, if the answer must go to the terminal?
