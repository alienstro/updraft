# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Developers who want to try computer-use agents on their own Mac, with their own model or a local one, and who want to see each click before it happens. They meet Updraft first on the GitHub README, a launch post (X, Hacker News) and its short video, then try `make demo` in a terminal.

## Product Purpose

Updraft is an open-source macOS computer-use agent that works with any model. You speak or type a task; it captures the screen, asks the model for the next action, draws a numbered ring where it will act, and acts only after you confirm. Success: a developer understands the safety model in seconds, runs the demo, and trusts it enough to try `--live`.

## Positioning

Dry run is the default: Updraft plans and marks every step on the real screen and clicks nothing until you add `--live`. Every planned action is shown as a ring with a status (safe, needs your review, blocked) before anything moves. Any model (Anthropic, OpenAI-compatible, local through Ollama), your own keys, no telemetry, MIT.

## Operating Context

- Read on GitHub in light and dark themes, at about 800 to 900 px wide for README images.
- Shared as a launch post with a hook GIF and a short video.
- Tried in a terminal: `make demo` writes `runs/demo.png`, `make doctor` checks permissions.
- Live runs happen on macOS 14+ over the user's real desktop; Esc twice or moving the mouse takes back control.

## Capabilities and Constraints

- Modes: dry run (default), `--live` (confirm each action), `--live --confirm risky` (pauses on send, delete, buy, post).
- Safety statuses: safe, review, blocked.
- The demo desktop, notes and data are synthetic and must be labeled as sample data where a visitor could mistake them for real use.
- Python 3.11+, Pillow is the only runtime dependency; README images are rendered from HTML by a dev-only tool.
- Undecided: no live-run recording exists yet; it needs a Mac.

## Brand Commitments

- The name "Updraft" is fixed. Everything else (logo, headline, colors) may change.

## Evidence on Hand

- Real output of `make demo`: `runs/demo.png` and `runs/steps/step-0*.png` (synthetic desktop).
- No users, testimonials, benchmarks or press exist. Do not invent any.

## Product Principles

1. Show before acting: the plan is visible before the mouse moves.
2. The human always wins: stop and take-back are one gesture away.
3. Bring your own model and keys; nothing phones home.
4. Honest preview: label sample data, never imply a capability that is not built.

## Assumptions

Decisions made during the ship-fast run that the owner did not make (2026-12-16):

- The app's own UI is the overlay marks on the screen and the terminal prompt. The five app screens (main, empty, busy, error, confirm) mock those two parts.
- The overlay uses the ring colours of DESIGN.md, so the real screenshots match the launch images.
- The sample desktop that the demo acts on is a stage, not Updraft's design. Its source lives in `tools/backdrop/`.
- The README shows two real `make demo` frames as app screenshots, and links the launch video.
- `DESIGN.md` is kept as impeccable's compact map; the full text is in `.impeccable/design-full.md`.
- impeccable's build path is code-first, because no image generation runs in this setup.

Run u4, the professional redesign (2026-12-16). The owner asked for a professional look "like the Claude UI". I decided the rest:

- Look "Quiet desk": warm charcoal and warm off-white surfaces, a serif title voice (Source Serif 4), a clean grotesk for the work (Hanken Grotesk), and one clay accent (#d97757) for the product mark only. It follows the style of the Claude apps; it copies no Claude logo, name or asset.
- The cartoon cursor buddy, the speech bubbles, the hard offset shadows and the hand font are removed from the app and the launch kit.
- Green, orange and red stay the ring status colours, muted to sit with the warm neutrals. The mode chip (Dry run, Live, Stopped) is always neutral, because these colours mean only a step's status.
- The status card has a header (product mark and mode chip), a serif title, the task, the steps, the policy reason, and a footer with real keycaps.
- The confirm footer tells how to reach the terminal without the mouse (Cmd Tab), because a mouse move takes back control. It shows that y and n need Return, and that n stops the run.
- Steps that already ran get no ring in the mocks either, because the screen changed after them. This matches the app.
- The sample desktop wallpaper is a muted slate-to-sand gradient, so the overlay, not the wallpaper, holds the eye.
