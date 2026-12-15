# release-files: Makefile, install script, CI, safety files, license and version pins

## Context
Updraft is an open-source macOS computer-use agent that works with any model (Python 3.11+,
package in `src/updraft/`, command `updraft` with subcommands `run`, `demo`, `doctor`,
`shot`). Dry run is the default. Read `docs/CONTRACT.md` for the product and its parts.
Other parts write the Python code at the same time; this part writes the repo files around it.
This part owns `Makefile`, `scripts/install.sh`, `.github/workflows/ci.yml`, `CONTRIBUTING.md`,
`SECURITY.md`, `.env.example`, `LICENSE`, `tests/test_release_files.py`, and the version pins
in `pyproject.toml` (only the pins; do not change anything else in it).
Use fake data only. Never write a real name, email, key or token. The license holder is
"Updraft contributors". Do not name other products anywhere in these files.

## Tasks (8 at most)
1. `Makefile` — first line a comment: everything stays inside this folder. `.DEFAULT_GOAL :=
   help` and `.NOTPARALLEL:`. Targets: `help` (lists the targets with one plain line each,
   parsed from `## ` comments), `app` (runs `scripts/install.sh`), `app-debug` (same, with
   `UPDRAFT_DEV=1`), `demo` (`.venv/bin/updraft demo --out runs`; it needs no key and no
   network), `doctor` (`.venv/bin/updraft doctor`), `test` (`.venv/bin/python -m pytest`),
   `clean` (removes `.venv`, `runs`, build output and caches). `demo`, `doctor` and `test`
   depend on a `.venv` stamp target that runs the install script when `.venv` is missing.
2. `scripts/install.sh` — `set -euo pipefail`; finds python3.11+ (fails with a plain message
   if missing); creates `.venv` in the repo folder; installs `-e '.[dev]'`, plus `'.[mac]'` on
   macOS; prints the next commands. Works on Linux and macOS. It never writes outside the repo
   folder except the pip cache.
3. `.github/workflows/ci.yml` — on push to `main`, pull requests and `workflow_dispatch`;
   `permissions: contents: read`; a `concurrency` group that cancels old runs;
   `timeout-minutes: 15`; a matrix of `ubuntu-latest` and `macos-14` with Python 3.11 and
   3.12; steps: checkout and setup-python pinned to commit SHAs with the version in a comment
   (use `actions/checkout` v4.2.2 SHA `11bd71901bbe5b1630ceea73d27597364c9af683` and
   `actions/setup-python` v5.3.0 SHA `0b93645e9fea7318ecaed2b359559ac225c90a2b`), print
   versions, `bash scripts/install.sh`, `make test`, `make demo` and check that
   `runs/demo.png` exists, then a secret scan with a pinned gitleaks binary or a plain `grep`
   step for key patterns (`sk-`, `sk-ant-`, `AKIA`) that fails on a match outside tests.
4. `CONTRIBUTING.md` — setup in 3 commands; numbered safety rules (tests stay offline, dry run
   stays the default, no vendor SDKs where a thin HTTP client works, no telemetry, exact
   version pins with a reason, no secrets in code, tests, fixtures or history, live macOS code
   lives in `macos.py` files marked MAC-LIVE); "How to add a model provider" in 4 steps
   (`src/updraft/core/providers.py`, `make_model`, a mock-transport test, the README table).
5. `SECURITY.md` — a private report path (GitHub private vulnerability reporting on the repo);
   "What the project guarantees" (dry run by default; confirmation before live actions; review
   pause for send, delete and similar steps; Esc twice and a mouse move stop a run; keys read
   from the environment at call time and never written to disk; no telemetry); "What you
   should know" (in a live run, screenshots and the task go to the model provider you chose;
   how to limit it: use a local model with `ollama:`, use dry run, close private windows).
6. `.env.example` — a comment that Updraft reads keys at call time and never writes them to
   disk; required group: `UPDRAFT_MODEL=`; optional group: `ANTHROPIC_API_KEY=`,
   `OPENAI_API_KEY=`, `UPDRAFT_BASE_URL=`, `UPDRAFT_API_KEY=`, `UPDRAFT_STT_BASE_URL=`,
   `UPDRAFT_STT_API_KEY=`, each empty.
7. `LICENSE` — MIT, 2026, "Updraft contributors". In `pyproject.toml`, pin `pillow` and
   `pytest` to the exact versions that pip installs in your `.venv` (`==`), each with a
   one-line reason comment. Leave the `mac` extra unpinned with a comment that the pins are
   set after the first Mac check.
8. `tests/test_release_files.py` — offline checks: each file exists; `make help` lists every
   target; `.env.example` values are all empty; the CI file pins every `uses:` to a 40-char
   SHA; `bash -n scripts/install.sh` passes; no file in the repo (outside `.venv`, `.git`)
   matches the key patterns.

## Done when
- Done list 5: `make test` is the one test entry point, and CI runs the same targets.
- Done list 1 and 2 (release side): `make demo` calls `updraft demo --out runs`.

## Check
`bash scripts/install.sh && .venv/bin/python -m pytest tests/test_release_files.py -q && make help`

## Do not touch
`src/`, `tests/` other than `tests/test_release_files.py`, `docs/`, `plans/`, `README.md`.

## Fix
The existing files are your earlier work; keep them and fix these review FAIL points:
- `.github/workflows/ci.yml` — the secret scan matches its own pattern text (`sk-ant-`) on every
  run, so CI never passes. Use the same anchored, lengthened patterns as the test (such as
  `(^|[^A-Za-z0-9])sk-ant-[A-Za-z0-9_-]{20,}`, `(^|[^A-Za-z0-9])sk-[A-Za-z0-9]{20,}`,
  `AKIA[0-9A-Z]{16}`) so neither file matches itself, and exclude `.venv` and `.git`.
- `Makefile` — `make app` and `make app-debug` must leave the `.venv` stamp, so a following
  `make test` does not install again (touch the stamp in `scripts/install.sh` at the end).
- `scripts/install.sh` — honor a `PYTHON=` override first, then plain `python3` if it is
  3.11+, then `python3.13`, `python3.12`, `python3.11`; set `PYTHON` from setup-python's
  output in the CI matrix so CI tests the matrix version.
- In this sandbox, reads of `.env.*` are denied: make `tests/test_release_files.py` skip (not
  fail) the two `.env.example` checks only when reading raises `PermissionError`.
