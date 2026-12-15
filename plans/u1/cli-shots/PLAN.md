# cli-shots: the `updraft` command (run, demo, doctor, shot) and the fake desktop stage

## Context
Updraft is an open-source macOS computer-use agent that works with any model. The user speaks
or types a task; it sees the screen, plans the clicks, shows where it will act, and acts only
after the user confirms. Dry run is the default.
Read `docs/CONTRACT.md` first, then `src/updraft/types.py`, `src/updraft/interfaces.py` and
`src/updraft/imaging.py`. These files are fixed: do not edit them.
This part owns `src/updraft/cli/`, `src/updraft/shots/`, `tests/cli/` and `tests/shots/`.
The parts core, act, voice and overlay are built at the same time and are NOT in your tree
yet. Write the CLI against the exact names in `docs/CONTRACT.md` and import them inside the
command functions (not at module top), so `import updraft.cli.main` works now. In tests,
replace those imports with stand-ins via `monkeypatch` (for example `monkeypatch.setitem(
sys.modules, "updraft.core", fake_module)`), and test the CLI wiring, the output text and the
files written. The orchestrator runs the real end-to-end demo after the merge.
Use only Pillow drawing and `ImageFont.load_default(size=...)`. Use fake sample data only (no
real names, emails or keys). No brand names of other products in any drawing.
Setup: `python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'`.

## Tasks (8 at most)
1. `shots/stage.py` — `render_desktop(width, height, theme)`: a fixed fake macOS-like desktop
   drawn with code: a gradient wallpaper, a menu bar with a fake clock "9:41", a dock with
   simple generic icons labeled Notes, Mail, Files, Browser, Settings, and a fake "Notes"
   window with a "New Note" button, a note list with fake notes and a "Send" button. Export
   `DEMO_TARGETS: dict[str, Point]` with the centers of the dock Notes icon, the New Note
   button, the note body and the Send button (computed from the same layout constants).
2. `cli/demo.py` — `demo_actions() -> list[Action]` for the task "open Notes and send today's
   checklist to the team": click dock Notes, click New Note, TYPE a fake checklist, click Send
   (a REVIEW step), DONE. `run_demo(out_dir) -> int`: builds `ScriptedModel`, `FakeScreen`
   with the stage, `FakeActuator`, `FakeInputMonitor`, `ImageOverlay(out_dir / "steps")`, and
   `Agent` in DRY_RUN; prints a header, then one line per step ("1. click Notes icon at
   (x, y) — SAFE — <reason>"), then a "Safety decisions" summary (counts by risk and the REVIEW
   steps that would pause), and "Nothing was clicked: dry run."; writes `out_dir/demo.png` =
   `render_marks` of the stage frame with all the click decisions. No network, no key.
3. `cli/confirm.py` — `TerminalConfirmer(input_fn=input, output=sys.stdout)`: prints the step,
   the risk and the reason, asks "Run this step? [y/N]", treats anything but y/yes as no,
   and treats EOF or KeyboardInterrupt as no.
4. `cli/main.py` — `main(argv)` with argparse subcommands `run`, `demo`, `doctor`, `shot` as in
   `docs/CONTRACT.md`. `run` is a dry run unless `--live`; `--live` prints a warning box that
   says what it will control and that Esc twice or a mouse move stops it, uses
   `make_live_backend()`, `make_live_overlay()`, `TerminalConfirmer`, and `make_live_voice()`
   with `--voice` or `TextEvents()` otherwise; it prints each step as it happens. The model
   comes from `--model`, else `UPDRAFT_MODEL`, else "anthropic:claude-sonnet-5-5". A live
   run on Linux exits 2 with the plain RuntimeError message, no traceback. Exit codes: 0 done,
   1 stopped (killed, declined, took control, user stop), 2 error.
5. `cli/doctor.py` — prints OS and Python, each permission from `default_permission_probe()`
   with its fix, which API key env vars are set (only "set"/"missing", never the value), the
   model spec and whether it parses with `make_model`. Exit 0 always.
6. `shots/screens.py` + `updraft shot NAME` — render app screens with fake data, each a
   rounded panel on the stage: `popover` (task box, mic state, model name), `onboarding` (the
   three permissions with check states), `states` (listening, planning, waiting for confirm,
   acting, stopped), `confirm` (the confirmation card for the Send step with Review badge),
   `stage` (the bare desktop). Write `<out>/updraft-app-<name>-<theme>.png`.
7. Tests in `tests/cli/` and `tests/shots/`: the stage size and that DEMO_TARGETS lie inside
   it; `demo_actions` has a REVIEW-worthy Send step; `run_demo` with stand-ins prints the plan
   and the safety summary and writes `demo.png`; TerminalConfirmer yes/no/EOF; `main(["run",
   "--live", "x"])` on Linux exits 2 with the message; doctor never prints a key value (set a
   fake key in the env and check the output); each shot name writes a PNG.

## Done when
- Done list 1: `updraft demo` runs offline with a scripted fake model and prints the plan and
  the safety decisions.
- Done list 2: `updraft demo` writes `runs/demo.png`, a sample screen with a ring where it would
  click.
- Done list 3 (cli side): `updraft run --live "open Notes"` wires the real backends (checked on
  a Mac later).
- Done list 5: `tests/cli` and `tests/shots` pass offline.

## Check
`.venv/bin/python -m pytest tests/cli tests/shots -q`

## Do not touch
`src/updraft/core/`, `src/updraft/act/`, `src/updraft/voice/`, `src/updraft/overlay/`,
`tests/core/`, `tests/act/`, `tests/voice/`, `tests/overlay/`, `Makefile`, `scripts/`,
`.github/`, `pyproject.toml`, `src/updraft/types.py`, `src/updraft/interfaces.py`,
`src/updraft/imaging.py`.
