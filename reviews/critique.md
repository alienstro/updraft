OPEN CRITICAL/HIGH: 0

## Re-review (after commits 4589b1a and 60717d7)

Scope: check F1 and look for any new P0 or P1. Read-only.

- **F1: fixed.** `_chip` in src/updraft/overlay/card.py now returns `pal.muted` for "Stopped", "Dry run" and "Live".
  - runs/states/confirm.png: the "Live" chip is neutral grey.
  - runs/states/error.png: the "Stopped" chip is neutral grey. It no longer matches the red "Blocked" key.
  - assets/updraft-feature-how-it-works.png: the step 5 "Ask" disc is neutral, like the other five discs.
  - assets/updraft-readme-hero-dark.png: the "Live" chip is neutral. Amber now marks only ring 3, the "3" step disc and the word "review".
- **F4: fixed in source.** tools/assets/modes.html shows `updraft run --live --confirm risky "..."`. I did not open the re-rendered modes PNG again.
- **New P0 or P1: none.**
- **New P3 (F16):** the confirm footer now says "Cmd Tab: Go to the terminal". Cmd+Tab goes to the last app that the user used. That app is not always the terminal, for example after the user looks at Notes. Fix: write "Cmd Tab to your terminal", or show the terminal app name.
- Still open: F3 (reason line "The label has the word send."), F5 (hero crop still starts at "3) send the recap"), F8 ("Answer in the terminal" is still muted). F2 is next in the coordinator's plan.


⚠️ DEGRADED: single-context (delegated read-only run)

# Updraft overlay and launch kit: design critique (branch ship/u4)

The earlier review follows. Earlier totals (30/40) are from the first pass and are not re-scored.

Mode: Operate (the overlay). The launch assets are judged against the same brief.
Pinned look (warm neutrals, Source Serif 4, Hanken Grotesk, one clay accent) is accepted as given.
README "Preview: known issues" items are not reported again.

## Evidence read

- design/tokens.css, design/screens/app-screen.css (also grep of design/screens/*.html for chip colours)
- runs/states: main.png, confirm.png, busy.png, error.png, empty.png
- runs/steps: step-01.png, step-02.png, step-03.png
- assets: updraft-readme-hero-dark.png, updraft-feature-how-it-works.png, updraft-feature-modes.png
- README.md lines 244-259 (known issues)

## Design Health Score

| # | Heuristic | Score | Key issue / next point |
|---|-----------|-------|------------------------|
| 1 | Visibility of System Status | 3 | Busy frame has no activity cue (F9) |
| 2 | Match System / Real World | 3 | Reason line reads like a keyword rule (F3) |
| 3 | User Control and Freedom | 3 | Esc Esc, mouse move and y/n are clear; the answer must go to the terminal (F8) |
| 4 | Consistency and Standards | 2 | Status colours used off-ring (F1); command prefix missing (F4) -> 3 |
| 5 | Error Prevention | 3 | Dry run default and review rings are strong |
| 6 | Recognition Rather Than Recall | 3 | Legend always visible; red never shown in any frame (F12) |
| 7 | Flexibility and Efficiency | 3 | Three modes, clear flags |
| 8 | Aesthetic and Minimalist Design | 3 | Calm, on-brief; legend shows in states with no rings (F10) |
| 9 | Error Recovery | 4 | error.png names the key, offers a local model and `updraft doctor` |
| 10 | Help and Documentation | 3 | Feature cards explain flow; "Point" card shows no ring (F7) |
| **Total** | | **30/40** | **Good** |

## Design Specificity Verdict

- **LLM assessment:** Authored for this product. The numbered ring with a halo, the step list that mirrors the rings, and the "Nothing was clicked" voice are specific to a confirm-first agent. The quiet charcoal card and serif titles meet the "like the Claude UI" brief without copying it. The weak spot is colour discipline: the product's one-meaning colour code leaks into chips and diagrams.
- **Deterministic scan:** see Assessment B. No findings.
- **Visual overlays:** not run (delegated read-only run; no browser injection).

## Overall Impression

The overlay is calm, legible at README size, and the safety story reads in seconds: rings, a matching step list, a colour key and a clear way out. The biggest risk is that amber and red also mean "Live" and "Stopped", so the colour key stops being a key. The biggest opportunity is the hero: it shows one ring and no key, so it does not teach the core idea that the app frames teach well.

## What's Working

1. Ring and list echo: each ring number and colour repeats in the card list (main.png, step-03.png), so the eye links the screen to the plan with no recall.
2. Reassurance copy at each state: "Nothing was clicked", "Step 3 waits for your yes", "Esc Esc Take back control" put the safety model in the user's words.
3. Error state (error.png): names the missing variable, offers `--model ollama:llava`, and points to `updraft doctor`. It is the best recovery screen in the set.

## Priority Issues

- **[F1 · P1 · FIXED in 4589b1a, 60717d7] Status colours are used off the rings.**
  - Where: confirm.png and hero ("Live" chip uses `--review-text`), error.png ("Stopped" chip uses `--blocked-text`), updraft-feature-how-it-works.png (step 5 "Ask" disc filled amber). Source: design/screens/confirm*.html, error*.html.
  - Why: tokens.css says the three colours "mark rings and steps, nothing else". In error.png a red "Stopped" chip sits above a legend that says "Blocked: never runs", so a missing-key error reads as a blocked action. In confirm.png the amber "Live" chip looks like a fourth review item.
  - Fix: give mode and state chips neutral `--fg-muted` text on `--surface-2`, with the icon as the only cue (shield for Live, alert for Stopped). If "Live" needs emphasis, use `--fg` weight 600, not a status hue. In how-it-works, mark step 5 with a neutral filled disc or a ring outline in `--fg`.
  - Command: /impeccable colorize
- **[F2 · P2] DESIGN.md and the surface brief describe a design that no longer ships.**
  - Where: DESIGN.md ("The Cursor Buddy", Baloo 2, Gaegu, buddy-blue #3d7bff, `tools/assets/buddy.svg`, which does not exist) and .impeccable/surfaces/tools-assets-hero-html.md ("playful", "Cartoon cursor buddy"). DESIGN.md was last changed in aef7bb2, before the "Quiet desk" tokens in acc91e3.
  - Why: every later design pass reads these files first and will pull the work back to the cartoon look. It also hides the real rules (clay accent for the mark only).
  - Fix: regenerate DESIGN.md from design/tokens.css and tools/assets/quiet.css, and rewrite the surface brief to the "Quiet desk" direction.
  - Command: /impeccable document
- **[F3 · P2] The reason line gives a keyword, not a reason, and it contradicts the modes card.**
  - Where: step-02.png "The text has the word send." under "Type the checklist"; step-03.png and confirm.png "The label has the word send."
  - Why: updraft-feature-modes.png says the tool "Stops for typing". The overlay instead says the typing step is review because of one word. A user infers that typing without "send" is safe. The second line reads as a string match, which lowers trust at the moment of the yes.
  - Fix: state the rule in user terms and match the modes card: "Typing: review" and "Sends a message: review". Keep the matched word as a quoted detail only: `Button label "Send"`.
  - Command: /impeccable clarify
- **[F4 · P2 · FIXED in 4589b1a] The third mode command cannot be copied as shown.**
  - Where: updraft-feature-modes.png, card "Ask when risky": `--live --confirm risky`.
  - Why: the other two cards show a full `updraft run ... "..."` command. The third shows flags only, so a copy-paste fails.
  - Fix: show `updraft run --live --confirm risky "..."`, and let the code chip wrap or shorten the card text.
  - Command: /impeccable clarify
- **[F5 · P2] The hero crop cuts text and hides the colour code.**
  - Where: updraft-readme-hero-dark.png, right frame.
  - Why: the crop starts mid-line at "3) send the recap" and cuts the Notes window at the left edge, so it reads as broken. It shows one amber ring and no colour key, so the hero does not teach "green runs, amber asks, red never" that main.png teaches.
  - Fix: crop so the editor line starts at its left edge, or crop above the editor text. Add the three-swatch key, or use the main.png plan frame with all three rings.
  - Command: /impeccable layout

## Persona Red Flags

- **Alex (power user):** copies the third command from the modes card and gets an error (F4). Must switch to the terminal to answer y/n while the prompt is on the overlay (F8).
- **Sam (accessibility):** status words ("safe", "review") back the colours in the list, which is good. The legend swatches are 18 px outline squares with 3 px strokes, which carry colour alone; the words beside them save it. The "Live" and "Stopped" chips add colour meanings that a colour-blind user cannot separate from the key (F1).
- **Project persona, "Dev on the README" (PRODUCT.md Users):** reads the hero at 850 px and sees one amber ring with no key (F5). Reads "The label has the word send" and asks whether Updraft only matches words (F3).
- **Project persona, "Cautious first live run":** on error.png sees a red "Stopped" chip and the red "Blocked" legend, and thinks a step was blocked, not that a key is missing (F1).

## Minor Observations

- F6 · P3 · error.png, all frames: the clay product mark (#d97757) is close in hue to blocked coral (#e8695c). Next to the red "Stopped" chip they read as one colour. Fixing F1 removes most of the clash.
- F7 · P3 · updraft-feature-how-it-works.png: "Point: A numbered ring marks the spot" shows no ring. The connector line also runs past step 6 to the right edge with no end. Draw a small ring glyph on step 4 and end the line at step 6.
- F8 · P3 · confirm.png: "Answer in the terminal" is in muted grey, the weakest text in the card, but it is the action the user must take. Set it in `--fg`.
- F9 · P3 · busy.png: "Asking the model" has no activity cue in the frame. Add a small static or animated progress mark next to the text, if the live overlay does not already animate.
- F10 · P3 · empty.png, error.png: the colour key stays on screen when no ring exists. Hide it until the first ring draws.
- F11 · P3 · busy.png, empty.png: the mono code lines (`anthropic:claude-sonnet-5-5`, `--live --confirm risky`) are the heaviest text in the card body and wrap so that "nothing" and "only on review steps" orphan. Use weight 400 for `.status code` and put each flag on its own line with its text after it.
- F12 · P3 · all frames: the key teaches red, but no frame shows a red ring. Add one blocked step (for example a "Delete" target) to the demo plan, or show one in a feature card.
- F13 · P3 · runs/states, runs/steps: the dock icons of the sample desktop (yellow Notes, green globe) sit near the ring hues. Desaturate the sample dock so only rings carry status colour.
- F14 · P3 · updraft-feature-modes.png: the only launch asset without the Updraft mark. Add it for set consistency.
- F15 · P3 · step-01.png: the title says "Planning step 1" while step 1 is already listed. This is the same defect as the known step-02 item; the known-issues line should name all step frames.

## Questions to Consider

- Should the card ever use a status hue, or should state live only in icons and words?
- Would the hero teach more with the full plan frame (three rings plus key) than with the confirm close-up?
- Can the y/n answer move into the overlay for live runs, so the decision sits next to the ring?

## Assessment B: detector

Command: `~/.claude/skills/impeccable/scripts/impeccable detect --no-advisory design tools/assets` (cwd: repo root)

```
3 files scanned with regex matching only (.css).
Rules that need a parsed page (tiny-text, low-contrast and other element rules) did not run on them; findings are an undercount, not a clean bill of health.
For the full check, scan the running dev server (npx impeccable detect http://localhost:PORT) or a static site's built .html.
exit=0
```

Extra checks: `detect --no-advisory --json tools/assets` returned `[]` (exit 0); `detect --no-advisory --json tools/assets/hero.html` returned `[]`.
Result: zero deterministic findings. The detector does not judge layout or colour meaning, so it did not catch F1-F15. No false positives. No browser overlay run.

## All Findings

| ID | P | H | Where | What | Fix |
|----|---|---|-------|------|-----|
| F1 (fixed) | P1 | 4 | confirm.png, error.png, hero, how-it-works; design/screens/confirm*.html, error*.html | "Live" amber, "Stopped" red, step 5 amber: status colours off-ring | Neutral chips; icon carries state |
| F2 | P2 | 4 | DESIGN.md, .impeccable/surfaces/tools-assets-hero-html.md | Docs describe the old cartoon buddy design | Regenerate DESIGN.md and brief from Quiet desk |
| F3 | P2 | 2 | step-02.png, step-03.png, confirm.png | Reason line is a keyword match and contradicts "Stops for typing" | Plain rule text: "Typing: review" |
| F4 (fixed) | P2 | 4 | updraft-feature-modes.png | `--live --confirm risky` lacks `updraft run` | Show the full command |
| F5 | P2 | 8 | updraft-readme-hero-dark.png | Crop cuts text mid-line; one ring, no key | Re-crop; add the three-colour key |
| F6 | P3 | 4 | error.png, all frames | Clay mark near blocked coral hue | Resolved mostly by F1 |
| F7 | P3 | 10 | updraft-feature-how-it-works.png | "Point" shows no ring; line runs past step 6 | Ring glyph; end line at step 6 |
| F8 | P3 | 3 | confirm.png | "Answer in the terminal" is muted | Use `--fg` |
| F9 | P3 | 1 | busy.png | No activity cue | Add progress mark |
| F10 | P3 | 8 | empty.png, error.png | Key shown with no rings | Hide until first ring |
| F11 | P3 | 8 | busy.png, empty.png | Heavy mono code, orphan wraps | Weight 400; one flag per line |
| F12 | P3 | 6 | all frames | Red never shown | Add a blocked step to the demo |
| F13 | P3 | 4 | runs/* | Sample dock icons near ring hues | Desaturate sample dock |
| F14 | P3 | 4 | updraft-feature-modes.png | No product mark | Add mark |
| F16 | P3 | 3 | confirm.png, hero | "Cmd Tab: Go to the terminal" is not always true | Name the terminal app |
| F15 | P3 | 1 | step-01.png | "Planning step 1" with step 1 listed (extends known step-02 item) | Widen the known-issue line, or fix the title |

## Run Notes

- Delegated read-only run: Assessment A ran inline; no sub-agents (user rule forbids them without consent).
- No snapshot persisted to .impeccable/critique (read-only run). No browser or live-server step.
- `impeccable context` reported DESIGN.md and the surface brief; they are stale (F2). No repair was run.

Questions skipped: delegated run
