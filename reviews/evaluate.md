OPEN CRITICAL/HIGH: 0

## Re-review (commit 4589b1a)

- **Major finding (confirm card sends the user to the terminal): fixed.** runs/states/confirm.png now shows "Answer in the terminal" with the rows Cmd Tab "Go to the terminal", y Return "Run this step", n Return "Stop the run" and Esc Esc "Take back control". `footer_for` in src/updraft/overlay/card.py matches. `handle_tap_event` in src/updraft/act/macos.py gives key presses only to the Esc detector and gives only mouse moves to the takeover detector, so Cmd Tab does not stop the run. A Mac check of the live path is still open (README known issue).
- **Earlier minor findings that the same commit also fixes:** the Return mismatch on the keycaps (fixed), the meaning of `n` (fixed, "Stop the run"), and the orange colour of the "Live" chip (fixed, the chip is neutral; the shield icon stays).
- **New critical or major problems in the confirm frame:** none.
- **New minor finding:** the README launch images still show the old card. assets/updraft-readme-hero-dark.png and assets/updraft-app-confirm-dark.png last changed in 60717d7 and still show `y` Run, `n` Stop and an orange "Live" chip. The README calls them real frames from the same renderer, so a reader learns the old flow. Change: render the launch images again from the current renderer.
- **New minor observation (not verified on a Mac):** Cmd Tab goes to the last active app. If the user used another app after the start of the run, one Cmd Tab does not reach the terminal. Change: name the terminal app on the card, or bring the terminal forward when a step waits.


# Updraft overlay, "Quiet desk" redesign (branch ship/u4): states, step frames and README hero

## Anti-Pattern Verdict
Minor Issues. The scan found no deceptive pattern, no fake urgency and no manipulative default. The default answer is No (`[y/N]`), dry run is the default, and sample data has a label. One common UX failure (an unclear handoff to the terminal) is a finding below.

## Priority Issues

### Critical
None.

### Major

**[FIXED in 4589b1a] The confirm card sends the user to the terminal, but the mouse path stops the run and the keyboard path can type into the target app**
- **What happens:** The confirm card says "Answer in the terminal" with `y` Run and `n` Stop (runs/states/confirm.png, assets/updraft-readme-hero-dark.png). Step 1 clicks into Notes, so Notes, not the terminal, has focus at step 3. The README Safety section says "A mouse move that Updraft did not make ends the run at once", and the main, empty and busy cards say "A mouse move also takes back control". `TerminalConfirmer` reads the answer with `input()` (src/updraft/cli/confirm.py:33). Nothing on the card tells the user how to reach the terminal without the mouse.
- **Why it matters:** In the core live task, a user who clicks the terminal ends the run, and a user who presses `y` at once types "y" into their real note, so "approve step 3" fails on both obvious paths.
- **Breaks:** user control and freedom, and visibility of system status. Inferred from the frames, the README and the code; the README says the live macOS paths have not run on a Mac yet, but this is a flow design gap, not a listed known issue.
- **Change:** Let Updraft take the answer key itself while a step waits (as it already listens for Esc Esc), or pause the mouse takeover during a confirm wait and tell the user on the card how to bring the terminal forward.

### Minor

**[FIXED in 4589b1a] The keycaps promise a one-key answer, but the terminal needs Return**
- **What happens:** The card shows single keycaps `y` Run and `n` Stop (runs/states/confirm.png). The prompt is `Run this step? [y/N] ` through `input()`, so the answer needs Return.
- **Why it matters:** A user presses `y`, sees nothing happen, and does not know if the step was approved.
- **Breaks:** consistency and standards.
- **Change:** Make the card match the real input (show Return), or make the answer a single key press.

**[FIXED in 4589b1a] "n Stop" does not say if it skips the step or ends the run**
- **What happens:** The confirm footer labels `n` as "Stop" (runs/states/confirm.png); the code records a "declined" step (src/updraft/types.py:97). The card does not say what happens to the rest of the plan.
- **Why it matters:** A user who wants to skip only the risky step cannot predict the result of `n`.
- **Breaks:** match between system and real world.
- **Change:** Name the effect of the answer on the whole run in the label.

**The policy reason states the matched rule, not the risk**
- **What happens:** The confirm card gives "The label has the word send." (runs/states/confirm.png) and step 2 gives "The text has the word send." (runs/steps/step-02.png). The README says every typing step is review in all cases, so the step-2 reason names the wrong cause.
- **Why it matters:** At the decision point the user learns which keyword matched, not what the step will do or why it is risky, and the step-2 reason is not true.
- **Breaks:** match between system and real world, and help users recognize errors before they happen (error prevention).
- **Change:** Write the reason as the effect on the user (what leaves the machine, what cannot be undone), and give the real rule for a typing step.

**The overlay does not show the text that a typing step will type**
- **What happens:** `step_text` renders a typing step as "Type {label}" and never shows `action.text` (src/updraft/overlay/card.py:60-61). In runs/steps/step-02.png the card says only "Type the checklist". The terminal prompt does show the text (`describe_action`, src/updraft/cli/confirm.py:15-16), and the dry-run frames saved to `runs/steps/` do not.
- **Why it matters:** The product promise is "see each action first", and for a typing step the text is the action; a dry-run reader cannot check it.
- **Breaks:** visibility of system status, and recognition rather than recall.
- **Change:** Show a short preview of the typed text under the typing step on the card.

**The ring colour key says "Review: always waits for your yes", but in `--live` every step waits**
- **What happens:** The key is the same in every state (runs/states/*.png). The empty card says "`--live` asks before each step" and the README says the same. The key implies that a safe step runs without a yes.
- **Why it matters:** A new user forms the wrong model of when Updraft acts without a question.
- **Breaks:** consistency and standards.
- **Change:** Make the key describe the risk only, or make it depend on the current mode.

**In a dry run, the rings of earlier steps go away although nothing ran**
- **What happens:** In runs/steps/step-02.png and step-03.png only the current ring is drawn, and the note editor is still empty. PRODUCT.md says that steps that already ran get no ring, but in a dry run no step ran.
- **Why it matters:** A reader of the dry-run frames can think that steps 1 and 2 ran, which weakens the main "nothing was clicked" message.
- **Breaks:** visibility of system status.
- **Change:** In a dry run, keep all planned rings and mark the current one, or show earlier steps as "planned, not run".

**[PARTLY FIXED in 4589b1a: colour now neutral, shield icon stays] The "Live" chip uses the review colour and a shield icon**
- **What happens:** The live chip is orange with a shield (runs/states/confirm.png, hero image; `_chip`, card.py:279). Orange means "review" in the key, and a shield means "protected".
- **Why it matters:** The most consequential mode looks like a safety feature, and the colour has two meanings on one card.
- **Breaks:** consistency and standards.
- **Change:** Give the live mode its own neutral, clear sign that does not use a status colour or a protection icon.

**The empty state says "Say the task" but shows no microphone state or start key**
- **What happens:** runs/states/empty.png says "Say the task, or type it in the terminal." The card does not show if the microphone listens now or how to start speech.
- **Why it matters:** A user does not know if they must press a key to speak, or if Updraft listens all the time, which is also a privacy question.
- **Breaks:** visibility of system status, and help and documentation.
- **Change:** Show the microphone state and the way to start speech on the empty card.

### Cosmetic

**The colour key shows in states that have no rings**
- **What happens:** The key is on the empty and error frames (runs/states/empty.png, error.png), where no ring is on the screen.
- **Why it matters:** It adds weight to a screen that must point at one next action.
- **Breaks:** aesthetic and minimalist design.
- **Change:** Show the key only when at least one ring is on the screen.

Known issues not repeated as new findings: "Planning step N" titles on step-02 and step-03 frames, every typing step marked review, rings that can cover the card, and live paths not run on a Mac (README "Preview: known issues").

## Positive Findings
- The error card is a model of recovery: it states that nothing was clicked, names the missing `ANTHROPIC_API_KEY`, gives a local-model choice, and points to `updraft doctor`.
- The dry-run card says "Nothing was clicked" and the exact flag to go live, so the safety model reads in seconds.
- The status words "safe", "review" and "blocked" appear as text next to each step, so the colours are never the only signal.
- The confirm card ties the ring number, the filled step number and the title together, with check marks on done steps.
- The default answer is No, and Esc Esc is visible on every working state.
- The "Sample desktop · fake data" and "Real app frame · sample desktop, fake data" labels keep the honest-preview principle.
- The Quiet desk look keeps the clay accent on the product mark only; the rings and the card hold the eye, not the wallpaper.
