# act: screen capture, mouse and keyboard, the Esc-twice kill switch, takeover and permissions

## Context
Updraft is an open-source macOS computer-use agent that works with any model. It captures the
screen, shows where it will act, and acts only after the user confirms. Dry run is the default.
This part sends input to the user's machine, so it must be strict and safe.
Read `docs/CONTRACT.md` first, then `src/updraft/types.py` and `src/updraft/interfaces.py`.
These three files and `src/updraft/imaging.py` are fixed: do not edit them.
This part owns `src/updraft/act/` and `tests/act/`. It exports from
`src/updraft/act/__init__.py`: `DoubleTapDetector`, `TakeoverDetector`, `FakeScreen`,
`FakeActuator`, `FakeInputMonitor`, `FakePermissionProbe`, `make_live_backend`,
`default_permission_probe`, with the exact signatures in `docs/CONTRACT.md`.
This Linux machine cannot run macOS APIs. Put every macOS call in `src/updraft/act/macos.py`,
import pyobjc lazily inside functions, and mark each live class or function with
`# MAC-LIVE: checked by hand on a Mac`. `import updraft.act` must work on Linux without pyobjc.
Setup: `python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'`.

## Tasks (8 at most)
1. `act/killswitch.py` — `DoubleTapDetector`: fires when the kill key (default "escape") is
   pressed twice within `window_s`; any other key between the taps resets it; once fired,
   `triggered` stays True. Injected clock, so tests need no sleep.
2. `act/takeover.py` — `TakeoverDetector`: ignores synthetic moves (made by the actuator);
   fires when a user move is more than `threshold_px` from the first user position it saw.
3. `act/fakes.py` — `FakeScreen`, `FakeActuator` (records `.performed`), `FakeInputMonitor`
   (built on the two detectors; `press_key` and `move_mouse` drive it), `FakePermissionProbe`.
4. `act/macos.py` (MAC-LIVE) — `MacScreen` (Quartz `CGWindowListCreateImage` of the main
   display, scaled to points, to a `Frame`); `MacActuator` (Quartz `CGEvent` mouse and key
   events, tagged with a fixed `kCGEventSourceUserData` value so the monitor can tell they are
   synthetic; OPEN_APP runs `["/usr/bin/open", "-a", name]` with an argument list, never a
   shell, after it re-checks the name against `^[A-Za-z0-9 ._-]{1,64}$`; TYPE uses
   `CGEventKeyboardSetUnicodeString`; WAIT sleeps at most 5 s); `MacInputMonitor` (a listen-only
   `CGEventTap` on a background thread for key-down and mouse-moved events, fed into the two
   detectors, skipping events that carry the synthetic tag); `MacPermissionProbe` (Screen
   Recording via `CGPreflightScreenCaptureAccess`, Accessibility via `AXIsProcessTrusted`,
   Microphone via `AVCaptureDevice.authorizationStatusForMediaType_`), each with a plain fix
   sentence that names the System Settings pane.
5. `act/__init__.py` — `make_live_backend()` returns the four Mac objects on macOS and raises
   `RuntimeError` with a plain message elsewhere; `default_permission_probe()` returns the Mac
   probe on macOS, else a probe that reports `granted=None` with the fix "Live mode needs
   macOS 14 or later.".
6. A key-name table shared by the actuator: the key names the core policy accepts (letters,
   digits, return, enter, tab, space, escape, delete, backspace, up, down, left, right, cmd,
   shift, option, ctrl, fn, f1-f12). Export it as `KEY_CODES` from `act/keys.py`.
7. Tests in `tests/act/`: double tap fires within the window and not outside it; another key
   resets it; it stays triggered; takeover ignores synthetic moves and small jitter; fakes
   implement the Protocols (`isinstance` with the runtime-checkable Protocols); FakeInputMonitor
   reports kill after two Esc presses; `make_live_backend` raises on Linux; the default probe
   reports unknown on Linux; `macos.py` can be imported on Linux without pyobjc (lazy imports).

## Done when
- Done list 4: Esc twice stops a live run, covered by unit tests here (the live tap is checked
  on a Mac later).
- Done list 3 (act side): the Mac actuator can open an app by name (checked on a Mac later).
- Done list 5: `tests/act` passes offline.

## Check
`.venv/bin/python -m pytest tests/act -q`

## Do not touch
`src/updraft/core/`, `src/updraft/voice/`, `src/updraft/overlay/`, `src/updraft/cli/`,
`src/updraft/shots/`, `tests/` outside `tests/act/`, `Makefile`, `scripts/`, `.github/`,
`pyproject.toml`, `src/updraft/types.py`, `src/updraft/interfaces.py`, `src/updraft/imaging.py`.

## Fix
The existing files are your earlier work; keep them and fix these review FAIL points:
- `act/macos.py` `MacInputMonitor.start()` — when `CGEventTapCreate` fails or the thread
  does not report ready within the wait, raise `RuntimeError` with a plain message (such as
  "Could not watch the keyboard: grant Accessibility to your terminal in System Settings >
  Privacy & Security > Accessibility."). A live run must never go on without the kill switch.
- `act/macos.py` tap callback — on `kCGEventTapDisabledByTimeout` and
  `kCGEventTapDisabledByUserInput`, call `CGEventTapEnable(tap, True)` and return the event.
- `act/macos.py` `MacScreen` — capture only the main display:
  `Q.CGDisplayBounds(Q.CGMainDisplayID())` as the rect, not `CGRectInfinite`.
- Notes to fix too: in `keys.py` map "delete" to forward delete (117) and "backspace" to 51,
  with a comment; count UTF-16 units for `CGEventKeyboardSetUnicodeString`; reject app names
  that start with "-" (here and in the regex check); in `stop()`, join the thread or stop the
  loop once ready; in the lazy-import test, assert `"Quartz" not in sys.modules` after
  `import updraft.act.macos`.
- Put the tap-callback decision logic (re-enable on disable events, skip synthetic events,
  feed the detectors) in a pure function that tests can call with fake event types, and test
  it.
