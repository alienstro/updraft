<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/updraft-logo-dark.png">
    <img src="assets/updraft-logo-light.png" alt="Updraft" width="360">
  </picture>
</h1>

<p align="center">
  <a href="../../actions/workflows/ci.yml"><img src="../../actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
  <img src="https://img.shields.io/badge/platform-macOS%2014%2B-lightgrey" alt="macOS 14+">
  <img src="https://img.shields.io/badge/status-preview-orange" alt="Preview">
</p>

<p align="center"><b>An open-source computer-use agent for your Mac. You see every click first.</b></p>

<p align="center">
  <img src="assets/updraft-hook-talk-small.gif" width="720"
       alt="Simulated run on a sample desktop with fake data. A user says 'open Notes and send today's checklist to the team'; Updraft draws a numbered ring on each place it would click, pauses in orange (review) before Send, and stops when the user presses Esc twice.">
</p>

Updraft is a macOS agent that works with any model. You speak or type a task. It looks at the
screen, asks your model for the next step, draws a ring where it will click, and acts only
after you confirm. It runs on Anthropic, OpenAI-compatible APIs, or a local model through
Ollama. **Dry run is the default**: nothing is clicked until you add `--live`. It is open
source, built so that you keep control of the model, the keys and the mouse.

## Try it in 60 seconds

Requires macOS 14+ and Python 3.11+ for live runs; the demo and the tests run on any OS.

```bash
git clone https://github.com/alienstro/updraft.git && cd updraft
make demo      # a scripted fake model plans a task; writes runs/demo.png. No key, no network
make doctor    # checks permissions, keys and the model, and says how to fix each
```

Then try a real task. It is a dry run: it plans and marks, and clicks nothing. It needs a model:
set `ANTHROPIC_API_KEY` for the default model, or use a local model with Ollama and no key.
Each step sends one screenshot of your screen to the model that you choose.

```bash
make app       # sets up .venv and installs the updraft command
export ANTHROPIC_API_KEY=sk-...                        # or: --model ollama:llava
.venv/bin/updraft run "open Notes"
```

Or download a release. Each [release](https://github.com/alienstro/updraft/releases) has a
standalone binary for Linux (x86_64) and, when its build passes, for macOS (Apple silicon), plus a
Python wheel that installs on both. The binaries are not signed yet.

```bash
tar -xzf updraft-v0.1.0-linux-x86_64.tar.gz
./updraft-v0.1.0-linux-x86_64/updraft demo     # or: pipx install updraft-0.1.0-py3-none-any.whl
```

On macOS, Gatekeeper blocks an unsigned binary. Run `xattr -d com.apple.quarantine updraft` on the
file once, or install the wheel with `pipx`.

## How it works

<img src="assets/updraft-feature-how-it-works.png" alt="Listen, look, plan, point, ask, act, then look again. Esc twice or a mouse move stops it at any time.">

```mermaid
flowchart LR
  U[You speak or type] --> E[Events: task, redirect, stop]
  E --> L{Kill switch or<br/>mouse moved?}
  L -- yes --> S[Stop: you have control]
  L -- no --> C[Capture the screen]
  C --> M[Model: next action]
  M --> P[Safety policy: safe / review / blocked]
  P --> O[Overlay: ring where it will act]
  O --> D{Dry run?}
  D -- yes --> R[Record the step]
  D -- no --> K{You confirm?}
  K -- no --> S
  K -- yes --> A[Act]
  A --> E
  R --> E
```

## Features

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/updraft-readme-hero-dark.png">
  <img src="assets/updraft-readme-hero-light.png" alt="See every click before it happens. A real Updraft frame on a sample desktop: numbered rings mark each planned step, and the card shows that step 3, click Send, waits for your yes.">
</picture>

- **Shows before it acts.** Every step gets a numbered ring on the screen, in green (safe), orange (review) or red (blocked). A card lists the task and the steps.
- **Dry run by default.** Without `--live`, Updraft plans and marks each step and saves the marked frames to `runs/steps/`; it never touches the mouse or keyboard.
- **Confirms every step.** In live mode it asks before each action; with `--confirm risky` it runs only the steps that its rules know as low risk (such as New Note or a scroll) and pauses for all other steps: typing, a send, delete, buy or post, and each click that it does not know.
- **You win, always.** Press Esc twice, or just move the mouse, and the run stops before its next action.
- **Talk and change your mind.** It starts while you still talk. Say or type "stop", or "actually, open Mail instead", and it follows the new task.
- **Any model.** One `vendor:model` string picks the backend: hosted, OpenAI-compatible or local.
- **No SDKs, no telemetry.** Model calls are plain HTTPS from the standard library; keys are read at call time and never written to disk.

### Screenshots

Real frames from `make demo` on the sample desktop (fake data). Nothing was clicked. The first
image is the dry-run plan. The second image is the confirm frame that `make demo` saves to
`runs/states/confirm.png`: it shows the card of a live run at step 3, with the same renderer.
The launch images and the hook GIF use the same real frames.

<img src="assets/updraft-app-plan-dark.png" alt="The overlay marks three planned steps on a sample desktop: one green safe click and two orange steps that wait for a yes. A card lists the task and the steps." width="720">

<img src="assets/updraft-app-confirm-dark.png" alt="In a live run, step 3, click Send, waits for your yes. Steps 1 and 2 are done." width="720">

The 26-second launch video: [assets/updraft-launch.mp4](assets/updraft-launch.mp4).

## Command line

Plan a task without acting (the default):

```bash
updraft run "open Notes and start a shopping list"
```

Act, confirming each step:

```bash
updraft run --live "open Notes"
```

Act, pausing only for risky steps, with your voice:

```bash
updraft run --live --confirm risky --voice "reply to the last message in Mail"
```

Pick a model:

```bash
updraft run --model ollama:llava "open Calendar"
```

Offline demo, health check and app screenshots:

```bash
updraft demo --out runs
updraft doctor
updraft shot confirm --theme light --out assets
```

Exit codes: `0` done, `1` stopped (Esc twice, mouse moved, declined, or "stop"), `2` error.

## Modes

<img src="assets/updraft-feature-modes.png" alt="Dry run, live with confirm each, and live with confirm risky.">

| Mode | What it does | Why |
|---|---|---|
| Dry run (default) | Plans, marks and saves each step; never clicks | See what a model would do before you trust it |
| `--live` | Asks before every action | Full control while you learn how it behaves |
| `--live --confirm risky` | Runs known low-risk steps; pauses for typing, send, delete, buy, post and unknown clicks | Fewer prompts, the same guard on steps you cannot undo |

## Permissions

A live run needs three macOS permissions for the app that runs Updraft (such as Terminal).
`make doctor` checks each one and tells you where to grant it.

| Permission | What it does | Why |
|---|---|---|
| Screen Recording | Lets Updraft capture the screen | The model must see the screen to plan |
| Accessibility | Lets it click, type and watch for Esc | Acting, plus the kill switch and the takeover check |
| Microphone | Lets it hear you with `--voice` | Talk instead of type; not needed for typed runs |

## Use any model

Set `--model` or `UPDRAFT_MODEL`. The default is `anthropic:claude-sonnet-5-5`.

| Model string | Backend | Key |
|---|---|---|
| `anthropic:<model id>` | Anthropic Messages API | `ANTHROPIC_API_KEY` |
| `openai:<model id>` | OpenAI chat completions | `OPENAI_API_KEY` |
| `ollama:<model>` | Local Ollama at `localhost:11434` | none |
| `compat:<model>` | Any OpenAI-compatible server at `UPDRAFT_BASE_URL` | `UPDRAFT_API_KEY` |
| `fake:scripted` | A scripted fake for tests and the demo | none |

Voice uses an OpenAI-compatible `/audio/transcriptions` endpoint: `UPDRAFT_STT_BASE_URL` and
`UPDRAFT_STT_API_KEY`, else `OPENAI_API_KEY`.

## Why it feels fast

- **One step at a time.** The model returns one small JSON action per turn, so the first ring shows after a single round trip instead of a full plan.
- **It starts while you talk.** Partial speech updates the task between steps; it does not wait for the end of your sentence.
- **Local guards.** The safety policy, the kill switch and the takeover check run on your Mac with no network call.
- **Measured:** `make test` runs 159 offline tests in about 3.3 s on a 16-core Linux mini PC.

## Updraft compared

<img src="assets/updraft-feature-compare.png" alt="Updraft compared with closed screen agents in general.">

| | Updraft | Closed screen agents |
|---|---|---|
| Open source | Yes, MIT | Usually not |
| Models | Any: hosted, OpenAI-compatible or local | Usually the vendor's own |
| Platforms | macOS 14+ (live); demo on any OS | Varies |
| Price | Free; you pay your model provider | Varies |
| Dry run by default | Yes | Varies |

Details for other products as of December 2026. Check each vendor's own page for current terms.

## Action reference

The model answers with exactly one JSON object per step:

```json
{"kind": "click", "x": 214, "y": 181, "label": "New Note button", "reason": "a new note gives the checklist a clean page"}
```

| `kind` | Fields | Notes |
|---|---|---|
| `click`, `double_click` | `x`, `y`, `label` | Pixels of the captured frame |
| `type` | `text` | Up to 2000 characters, no control characters |
| `key` | `keys`, such as `["cmd", "n"]` | Return and Enter pause for review |
| `scroll` | `x`, `y`, `amount` | Negative is up |
| `open_app` | `text`, such as `"Notes"` | Letters, digits, space, `.`, `_`, `-` only |
| `wait` | `amount` in ms | At most 5 s |
| `done` | `text` | A short summary; ends the run |

## Safety

- **Dry run is the default.** Live mode needs `--live` on every run.
- **Kill switch.** Esc twice stops the run before its next action.
- **Your input wins.** A mouse move that Updraft did not make ends the run at once.
- **Confirmations.** Every live step asks first, unless you choose `--confirm risky`. Then only known low-risk steps run without a question; typing, a send, delete, buy or post, and each unknown click pause.
- **Blocked steps.** Clicks outside the screen, odd app names and unknown keys never run.
- **No telemetry.** Updraft sends nothing anywhere except to the model you chose.
- **Local only.** No server, no open port.

Read [SECURITY.md](SECURITY.md) for what leaves your machine and how to limit it.

## FAQ

**Do I need an API key?** Not for `make demo` or the tests. For real runs, set the key for your model, or use `ollama:` with no key.

**Where do my keys go?** Updraft reads them from the environment at call time. It never writes them to disk or logs them; `updraft doctor` shows only "set" or "missing".

**What leaves my Mac?** In a run, the screenshot and the task go to the model provider you chose. With `ollama:`, nothing leaves your Mac.

**How do I take back control?** Press Esc twice or move the mouse. At a prompt, anything but `y` is a no.

**Why does it ask so often?** Live mode confirms every step by default. Use `--confirm risky` once you trust a task.

**It says "Could not watch the keyboard".** Grant Accessibility to your terminal in System Settings > Privacy & Security > Accessibility, then run again. Updraft will not start a live run without its kill switch.

**Does it work on Linux or Windows?** The demo and the tests do. Live mode is macOS only for now.

## Roadmap

- A menu-bar app with the popover, onboarding and confirm screens from `updraft shot`.
- Streaming speech-to-text, so partial words arrive faster than one-second chunks.
- An MCP server, so other agents can ask Updraft to act with the same confirmations.
- Recorded runs you can replay in dry run.

**Preview: known issues**

- The live macOS paths (screen capture, input, kill-switch tap, overlay window, microphone) are written and unit-tested through fakes, but not yet run on a Mac.
- Every typing (`type`) step is marked "review", also when it only writes a note.
- A key press without Return or Enter counts as safe, so a shortcut such as Cmd+Q also counts as safe.
- One known low-risk word makes a click safe, so a label such as "Close without saving" counts as safe.
- A dry run stops when the model proposes the same step twice, also for a real "scroll again" plan.
- A dry run that ends by a repeated step or the step limit keeps "Planning step N" on its last frame.
- In the dry-run step frames, the title says "Planning step N" although step N is already listed.
- The reason line names the matched word ("The label has the word send."), not the risk itself.
- Cmd Tab goes to the last app that you used, which is not always the terminal.
- `y` and `n` need Return; the overlay does not show the text that a typing step will type.
- The colour key also shows on the empty and error screens, and no demo frame shows a red (blocked) ring.
- The busy card has no progress mark next to "Asking the model".
- The busy card of a live run does not show the model name.
- The `updraft shot` screens (popover, onboarding) still use the old panel style.
- The light-theme overlay frames are not yet checked by a reviewer.
- When no screen corner is free, the rings are painted over the card, and they can cover its text.
- The feature cards and the app screenshots are dark only; the logo and the hero have a light version.
- The live overlay is drawn on the main display only.
- The `mac` extra (pyobjc, sounddevice) is not pinned yet.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md), then run `make test`. Tests stay offline.

## License

[MIT](LICENSE), © 2026 Updraft contributors. Model names belong to their owners; Updraft is
not affiliated with any model provider.
