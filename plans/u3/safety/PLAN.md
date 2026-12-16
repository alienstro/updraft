# safety: "safe" means the policy recognised a low-risk action, and a dry run plans honestly

## Context
Updraft is a macOS computer-use agent. `src/updraft/core/safety.py` decides safe, review or
blocked for each action. Today "review" is set only when the model's label, reason or text has a
risky word, so a Send button that the model calls "blue button" is "safe", and
`--live --confirm risky` clicks it with no question. A UX review rated this major. This part owns
`src/updraft/core/`, `src/updraft/cli/demo.py`, `src/updraft/overlay/card.py` and their tests.
The demo plan must keep its colours: click New Note = safe, type the checklist = review,
click Send = review.

## Tasks (8 at most)
1. Make the policy default-deny. An action is SAFE only when the policy recognises it as low risk:
   scroll, wait, a key press without Return or Enter, opening an app, or a click or double click
   whose label has a known low-risk word (such as new, open, next, back, cancel, close, search,
   tab, menu, view, show). Every other click, and every TYPE, is REVIEW. Keep the BLOCKED rules
   and the risky-word REVIEW rule.
2. Give each decision a plain reason from the policy, such as "The label has the word send." or
   "Typing text can change data, so you check it first." or "The policy does not know this
   target, so you check it first.".
3. In `demo.py` output, print the policy reason (not the model's reason) for each review or
   blocked step. On the overlay card, show the policy reason of the current review step as one
   muted line under the step list.
4. Dry run with a real model: tell the model in the prompt (`core/prompt.py`) that this is a dry
   run, nothing is clicked, and the screen will not change between steps. Stop the run when the
   model proposes the same action as the step before, and print "Stopped: the plan repeats a
   step. In a dry run the screen does not change.".
5. Update and add tests for 1 to 4: a Send-like click with a neutral label is REVIEW; New Note is
   SAFE; TYPE is REVIEW; the dry-run prompt line; the repeat stop.

## Done when
- `make demo` still shows step 1 safe, steps 2 and 3 review, and prints the policy reasons.
- A click labelled "blue button" is REVIEW in `--confirm risky`.

## Check
`.venv/bin/python -m pytest -q`

## Do not touch
`design/`, `tools/`, `assets/`, `README.md`, `video/`, `src/updraft/shots/`, `src/updraft/act/`.
