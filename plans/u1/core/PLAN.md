# core: the agent loop, the safety policy and the model providers for any model

## Context
Updraft is an open-source macOS computer-use agent that works with any model. The user speaks
or types a task; Updraft captures the screen, asks the model for the next action, shows a ring
where it will act, and acts only after the user confirms. Dry run is the default.
Read `docs/CONTRACT.md` first, then `src/updraft/types.py` and `src/updraft/interfaces.py`.
These three files are fixed: do not edit them.
This part owns `src/updraft/core/` and `tests/core/`. It exports from
`src/updraft/core/__init__.py`: `Agent`, `SafetyPolicy`, `ScriptedModel`, `make_model`, with
the exact signatures in `docs/CONTRACT.md`. Other parts (act, voice, overlay, cli) are built at
the same time, so do not import them: in tests, write small stand-ins for Screen, Actuator,
InputMonitor, Confirmer, Overlay and EventSource in `tests/core/conftest.py`.
Setup: `python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'`.

## Tasks (8 at most)
1. `core/agent.py` — `Agent.run(task)`. Each step, in this order: poll `events` (PARTIAL/FINAL
   replace the task text so it acts while the user still talks; REDIRECT replaces the task and
   clears nothing else; STOP ends with USER_STOPPED); call `on_event` for each event; check
   `monitor.kill_requested()` (KILLED) and `monitor.user_took_control()` (USER_TOOK_CONTROL);
   capture a frame; ask the model; decide with the policy; `overlay.show(frame, [decision])`.
   DONE ends the run. BLOCKED ends with BLOCKED and never executes. DRY_RUN never calls
   `actuator.perform` or `confirmer.confirm` and notes "dry run". LIVE: confirm every action for
   ConfirmPolicy.EACH, only REVIEW actions for RISKY; a "no" ends with DECLINED. Check
   `kill_requested()` again right before `perform`. Stop at `max_steps` (MAX_STEPS). Catch model
   errors into `StopReason.ERROR` with `error` set. Call `monitor.start()` at the start and
   `monitor.stop()` in a `finally`. Call `on_step` after each step.
2. `core/safety.py` — `SafetyPolicy.decide(action)`. REVIEW for words such as send, delete,
   remove, erase, trash, buy, purchase, pay, checkout, order, submit, post, publish, share,
   transfer, sign out, uninstall in the label, reason or typed text (whole words, any case), and
   for KEY combos with return/enter or cmd+delete/backspace. BLOCKED for a target outside the
   screen size (when known), TYPE text over 2000 chars or with control characters other than
   newline/tab, OPEN_APP names that do not match `^[A-Za-z0-9 ._-]{1,64}$`, and unknown key
   names. Every decision has a plain-words reason.
3. `core/fake.py` — `ScriptedModel`: returns the scripted actions in order, then DONE.
4. `core/providers.py` — thin `urllib.request` clients (no SDKs): Anthropic Messages API
   (`ANTHROPIC_API_KEY`), OpenAI-compatible chat completions (`OPENAI_API_KEY`; `ollama:` uses
   `http://localhost:11434/v1` with no key; `compat:` uses `UPDRAFT_BASE_URL` and
   `UPDRAFT_API_KEY`). Send the frame as a base64 PNG image, the task and a short history.
   Read keys at call time from the environment, never store or log them. Inject the transport
   (a callable) so tests use a mock. Timeout 60 s. A missing key raises a clear error that
   names the env var.
5. `core/prompt.py` — the system prompt that asks for exactly one JSON action
   (`{"kind": ..., "x": ..., "y": ..., "text": ..., "keys": [...], "amount": ..., "label": ...,
   "reason": ...}`) and `parse_action(text) -> Action` that accepts a fenced or bare JSON
   object and raises `ValueError` on anything else.
6. `make_model(spec)` in `core/providers.py`: "fake:scripted" (empty script), "anthropic:<id>",
   "openai:<id>", "ollama:<id>", "compat:<id>"; an unknown vendor raises `ValueError` that lists
   the valid ones.
7. Tests in `tests/core/`: dry run never acts; live EACH confirms every action; RISKY confirms
   only REVIEW; decline stops; kill before perform stops with no perform; user takeover stops;
   PARTIAL then REDIRECT changes the task the model sees; STOP event stops; max steps; model
   error; each policy rule; parse_action; each provider with a mock transport (request shape,
   key from env, missing key error).

## Done when
- Done list 1 (core side): the agent produces the plan and the safety decisions in dry run with
  a scripted fake model, and never acts in dry run.
- Done list 4 (core side): a kill request stops a live run before the next action.
- Done list 5: `tests/core` passes offline.

## Check
`.venv/bin/python -m pytest tests/core -q`

## Do not touch
`src/updraft/act/`, `src/updraft/voice/`, `src/updraft/overlay/`, `src/updraft/cli/`,
`src/updraft/shots/`, `tests/` outside `tests/core/`, `Makefile`, `scripts/`, `.github/`,
`pyproject.toml`, `src/updraft/types.py`, `src/updraft/interfaces.py`, `src/updraft/imaging.py`.
