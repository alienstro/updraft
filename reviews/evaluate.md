OPEN CRITICAL/HIGH: 0

Run u3. Tool: Intent `evaluate`. First run: OPEN CRITICAL/HIGH: 6.
The fixes are in the u3 safety and placement parts and in the launch assets. A second run checked each earlier Critical and High finding again.

## Second run

1 FIXED — src/updraft/core/safety.py:17-21,88-96: default-deny. A click is SAFE only when its label matches _LOW_RISK_RE (new, open, next, back, cancel, close, search, tab, menu, view, show). TYPE always gets REVIEW ("Typing text can change data, so you check it first."). Other clicks get REVIEW ("The policy does not know this target..."). The SAFE reason is now policy text, not the model reason (safety.py:49).
2 FIXED — src/updraft/core/prompt.py:23-25 DRY_RUN_NOTE goes into user_text when dry_run is true (prompt.py:96-97). The agent sets model.dry_run (agent.py:47), and both providers pass it (providers.py:62,95). agent.py:83-88 stops a dry run when the next action equals the last one (_same_step, agent.py:14-17). cli/main.py:13,169-170 prints REPEAT_MESSAGE.
3 FIXED — README.md:90-91 says the cursor character is the project mascot and the app draws only the rings, the status card and the key. README.md:255 repeats it under known limits. The shipped GIF assets/updraft-hook-talk-small.gif (middle frame checked) and runs/gif/f-000, f-025, f-039 show "Simulated run · sample desktop, fake data" (source tools/assets/gif.html:25).
4 FIXED — README.md:86-89 says the confirm frame is the real renderer output of `make demo` (runs/states/confirm.png) at step 3. Alt text README.md:95 says step 3, click Send, steps 1 and 2 done. assets/updraft-app-confirm-dark.png shows the typed note and a new "Team checklist / Now" item. It is pixel-identical to a fresh `demo` states/confirm.png.
5 FIXED — `demo` output shows the policy reason on review steps: "review — The text has the word send." and "review — The label has the word send.". src/updraft/overlay/card.py:263-265 prints the reason of the current step; the confirm image shows "The label has the word send."
6 FIXED — README.md:37-46: the real-task block says it is a dry run, names ANTHROPIC_API_KEY or Ollama with no key, has a privacy note ("Each step sends one screenshot of your screen to the model that you choose."), and explains `make app` ("sets up .venv and installs the updraft command"). README.md:228 adds "What leaves my Mac?".

Minor notes
- The dry-run plan card (demo.png) shows only "safe"/"review" for each row, not the policy reason. The CLI shows the reason, and the card shows it for the current step in a live run. This is acceptable.
- Default-deny still reads the model's own label for the low-risk word list. A label such as "Close" or "Open" gives SAFE. "close" can drop unsaved work in some apps. Consider moving "close" out of the low-risk list.
- A KEY action without Return/Enter is SAFE, so Cmd+Q or Cmd+W is SAFE. README.md:249 documents this. Consider REVIEW for cmd+q/cmd+w.
- The repeat stop compares only with the last step. A model that alternates between two steps (A, B, A, B) is not stopped until max_steps.
- The hook GIF alt text (README.md:19) does not say "simulated". The label in the frames covers it, but a screen-reader user does not get it.

## First run

OPEN CRITICAL/HIGH: 6

# Updraft (branch ship/u3): README, `make demo` output, overlay frames and launch images

Format of each finding: severity — where — problem — fix. Each finding also names the heuristic or the anti-pattern that it breaks.

## Anti-Pattern Verdict

Significant Issues. The launch images show a talking cursor that the app does not draw. The "Safe" label shows a risk judgment that only comes from the model's own words. Both findings are below. The scan found no prechecked consent, fake urgency, confirmshaming or opt-out burden.

## Priority Issues

### Critical

None.

### Major

1. major — `src/updraft/core/safety.py` `_review()`, the overlay legend "Safe: low risk", and the modes image "Runs safe steps on its own" — The policy sets "review" only when the model's own `label`, `reason` or `text` contains a word such as "send". The policy cannot see what is at the click point. If the model labels the Send button "blue button", the ring is green "Safe", and `--live --confirm risky` clicks it with no question. The green ring then tells the user that a send is low risk. — Fix: Show the status as the model's claim, not as a fact, and make `--confirm risky` also pause for each click whose target the policy cannot check, for example a click with no label or a click on an unknown control. Change the copy "Safe: low risk" and "Runs safe steps on its own" so that it says that the label comes from the model. (Breaks: error prevention; anti-pattern Simulated Understanding, because the UI implies an understanding of the screen that the policy does not have.)

2. major — dry run with a real model: `src/updraft/core/agent.py` loop, `src/updraft/core/prompt.py` `history_text()`, and the README step "Then try a real task" — In a dry run nothing acts, so each step captures the same screen again. The model gets "1. click ... (dry run)" with no explanation that the screen will not change. After step 1, the model plans against a screen where step 1 did not occur, so it can repeat step 1 or guess. The loop can run to `--max-steps 20`, and each step sends a screenshot to a paid provider. The dry run is the step that must build trust before `--live`, and this step gives a plan that the user cannot trust. — Fix: Tell the model that the run is a dry run and that the screen does not change, and stop the dry run when the model repeats an action or cannot continue without a real result. Show the user that steps after the first one are a guess. (Breaks: visibility of system status; match between system and real world.)

3. major — `assets/updraft-readme-hero-dark.png` (and light), `assets/updraft-feature-how-it-works.png`, `assets/updraft-feature-modes.png`, README hero alt text "The Updraft cursor buddy rings ..." — The launch images show a blue cursor character with speech bubbles: "Type the note here? I'll wait for your yes." and "First, I show you the plan." No code under `src/` draws a cursor character or a speech bubble. The real overlay is rings, a card and a legend (`runs/demo.png`). A user who installs Updraft after the hero image gets a different product. PRODUCT.md principle 4 says "never imply a capability that is not built". — Fix: Remove the character and the bubbles from images that show the app, or label each one as an illustration, and put the real overlay frame next to the hero. Change the hero alt text so that it does not name a "cursor buddy". (Breaks: consistency and standards; anti-pattern Bait and Switch, mild form, and Anthropomorphic Manipulation, mild form, because "I'll wait for your yes" gives the agent a human voice.)

4. major — README "Screenshots", `assets/updraft-app-confirm-dark.png` (same file as `runs/states/confirm.png`) — The caption says "Real output of `make demo` ... Nothing was clicked." The second image is titled "Live: step 3 waits". It shows steps 1 and 2 as done, but the note field is empty and no new note exists. The alt text says "Step 4, click Send", but the image shows step 3. A skeptical developer sees a frame that says "Live" under a caption that says "dry run", with done steps that did nothing. The image looks staged. — Fix: Label this frame as a mock of the confirm state, or make the frame show the result of steps 1 and 2, and make the alt text give the correct step number. (Breaks: consistency and standards; PRODUCT.md principle 4, honest preview.)

5. major — `make demo` terminal output (`src/updraft/cli/demo.py` line with `step.action.reason or step.decision.reason`) and the overlay card — The demo prints the model's reason, not the policy's reason. Step 2 shows "type ... — review — write today's checklist into the note". The user cannot see that the policy flagged the word "send" in the typed text. The overlay card never shows a reason for any status. The demo is the moment when the user must learn the safety model, and one of its two orange steps teaches a false rule: "typing is risky". — Fix: Show the policy's reason next to each review or blocked step, in the demo output and on the card, for example the word that caused the status. Keep the model's reason as a second line. (Breaks: visibility of system status; help users recognize, diagnose, and recover from errors.)

6. major — README "Try it in 60 seconds", the line "Then try a real task" with `make app` and `.venv/bin/updraft run "open Notes"` — The step does not say that the default model is `anthropic:claude-sonnet-5-5` and that it needs `ANTHROPIC_API_KEY`. A user with no key gets "Stopped: nothing was clicked / Missing ANTHROPIC_API_KEY" (`runs/states/error.png`). On Linux, the step sends a fake desktop image to a paid model, and the README does not say so before the run. `make app` sounds like it builds an app, but it only makes the `.venv`. The second step of the first-run path fails for most new users. — Fix: In the same block, give the key line and the no-key option with `--model ollama:<model>`, say that a real task sends the screen to the chosen provider, and say that on a non-Mac the model gets a fake desktop. Rename or explain `make app`. (Breaks: error prevention; help and documentation.)

### Minor

7. minor — `make demo` output, line "4. done — safe — the checklist is written and sent" — In a dry run the output says that the checklist is "sent". The last line then says "Nothing was clicked: dry run." The user must resolve the contradiction. — Fix: In a dry run, mark the model's "done" summary as the model's claim, not a result, and make the scripted fake model use words that fit a plan. (Breaks: visibility of system status.)

8. minor — `runs/steps/step-04.png` (last dry-run frame) — All steps are grey with no status, which is the same grey that means "done" in the live confirm frame. The safety statuses go away on the last frame. No line says that the plan ended. — Fix: Keep the status on each step in the last frame, use a style for "planned, not run" that is different from "done", and add an end line such as the plan count and "nothing ran". (Breaks: visibility of system status; consistency and standards.)

9. minor — `src/updraft/cli/main.py` live path calls `overlay.waiting()` after the task is set; `card.py` empty-state hints — At the start of a live run the card says "No task yet. Say it, or type it in the terminal." But `task` is a required argument, so the task exists. "Say it" is wrong without `--voice`. The card also lists CLI flags that the user cannot use in a run that already started. — Fix: Show the given task in the start state, offer voice only when `--voice` is on, and move the flag help to the README and `--help`. (Breaks: visibility of system status; match between system and real world.)

10. minor — overlay legend "Review: always waits for your yes" on every dry-run frame (`runs/demo.png`, `runs/states/main.png`) — In a dry run nothing waits. DESIGN.md also says "Don't ... use 'always'". — Fix: In a dry run, say what a review step will do in a live run, and remove "always". (Breaks: consistency and standards.)

11. minor — status names: overlay and CLI say "review"; the modes image says "Risky ones wait" and "Live, ask when risky"; the card hint says "--confirm risky asks only for review steps" without `--live`; the third modes card shows `--live --confirm risky` without `updraft run` — Two words name one status, and one command looks complete but is not. — Fix: Use one word for the status everywhere, and show the full command `updraft run --live --confirm risky "..."` in each place. (Breaks: consistency and standards.)

12. minor — confirm prompt "y run · n stop" (`runs/states/confirm.png`, `src/updraft/cli/confirm.py`) — A "no" ends the whole run (`StopReason.DECLINED`). The user cannot skip one step or give a new instruction at the prompt. — Fix: Add a choice to skip the step or to change the task at the prompt, and keep "stop" as a separate choice. (Breaks: user control and freedom.)

13. minor — `runs/states/error.png` and `card.py` `title_for()` — A missing key and a user stop both use the title "Stopped". The CLI separates them (exit code 1 is stopped, 2 is error). The hint says "Set the key" but does not show how. — Fix: Title an error as an error, and show the exact line that sets the key. (Breaks: consistency and standards; help users recognize, diagnose, and recover from errors.)

14. minor — README alt text of `assets/updraft-app-plan-dark.png`: "four planned steps: two green safe clicks and two orange steps" — The image shows three rings: one green and two orange. A screen-reader user gets a false description. — Fix: Make the alt text match the frame. (Breaks: accessibility, alt text.)

15. minor — `make demo` output lists "Saved .../demo.png" and "Saved .../states" — It does not say that the step frames are in `runs/steps/`, which the README promises. It does not say that `states/` holds mock frames, not frames of this run. — Fix: List the steps folder, and say that the states folder holds sample frames of each overlay state. (Breaks: visibility of system status.)

16. minor — `runs/demo.png` and the step frames — The frames show fake notes ("Team checklist", "Groceries") with no "sample data" label. The hero image has the label, but a user can share `demo.png` alone. PRODUCT.md requires the label where a visitor can mistake it for real use. — Fix: Put a small "sample desktop" label on each frame of the demo. (Breaks: PRODUCT.md principle 4, honest preview.)

17. minor — `assets/updraft-feature-how-it-works.png` "First, I show you the plan." — The agent plans one step at a time (README "Why it feels fast"). In a live run the user sees only the next step, not a plan. — Fix: Say that it shows each step before it acts. (Breaks: match between system and real world.)

### Cosmetic

18. cosmetic — `runs/demo.png` — The top edge of ring 2 touches the bottom edge of ring 3 at the Send button, so the two rings look joined. — Fix: Keep a gap between rings, or draw the later ring on top with a clear outline. (Breaks: aesthetic and minimalist design.)

19. cosmetic — overlay card — Flags and commands (`--live`, `--model ollama:llava`, `updraft doctor`) use the body font. They look like prose. — Fix: Show commands in a monospace style. (Breaks: consistency and standards.)

20. cosmetic — terminal output — `make demo` prints risk in lower case ("safe"), `updraft run` prints it in upper case ("SAFE"). — Fix: Use one case. (Breaks: consistency and standards.)

21. cosmetic — `assets/updraft-feature-modes.png` "This one? Say yes." — The user types `y` in the terminal; the prompt does not take a spoken yes. — Fix: Say "type y". (Breaks: match between system and real world.)

## Positive Findings

- Dry run is the default, and each dry-run frame says "Dry run: no clicks" at the top of the card.
- The Esc-twice and mouse-move hint is on every state of the card.
- The busy state "Asking the model for step 2…" keeps the user informed while the model works.
- The missing-key error names the problem, gives a no-key option and points to `updraft doctor`.
- The live terminal prompt shows the step, the risk and the policy reason, and the default answer is No.
- The hero labels "Sample desktop, fake data" and says "Try it: no key, no Mac".
- The README lists known issues in plain words, including the false "review" on typed text.
- The three ring colors are the same in the overlay, the legend and the launch images.
