# Updraft contract (run u1)

Updraft is an open-source macOS computer-use agent that works with any model. You speak or
type a task; it captures the screen, asks the model for the next action, shows a ring where it
will act, and acts only after you confirm. **Dry run is the default.**

The shared files are fixed: `src/updraft/types.py`, `src/updraft/interfaces.py`,
`src/updraft/imaging.py`, `pyproject.toml` (only the `release-files` part may pin versions in it).
Each part builds against them and exports the public names below from its package
`__init__.py`, with exactly these names and signatures, so the parts fit when merged.

Python 3.11+. The only runtime dependency is Pillow. No vendor SDKs: HTTP goes through
`urllib.request`. All tests are offline and run on Linux with fakes.

Every live macOS code path is in a file named `macos.py` inside its part, imports pyobjc
lazily inside functions, and carries the comment `# MAC-LIVE: checked by hand on a Mac` on the
class or function. Importing `updraft.<part>` must work on Linux without pyobjc.

## core — `updraft.core` (src/updraft/core/)

```python
class Agent:
    def __init__(self, model: Model, screen: Screen, actuator: Actuator,
                 monitor: InputMonitor, confirmer: Confirmer, overlay: Overlay,
                 events: EventSource | None = None, mode: Mode = Mode.DRY_RUN,
                 confirm_policy: ConfirmPolicy = ConfirmPolicy.EACH,
                 policy: "SafetyPolicy | None" = None, max_steps: int = 20,
                 on_step: Callable[[Step], None] | None = None,
                 on_event: Callable[[UserEvent], None] | None = None): ...
    def run(self, task: str) -> RunResult: ...

class SafetyPolicy:
    def __init__(self, screen_size: tuple[int, int] | None = None): ...
    def decide(self, action: Action) -> SafetyDecision: ...

class ScriptedModel:            # implements Model, name "fake:scripted"
    def __init__(self, actions: Sequence[Action], name: str = "fake:scripted"): ...

def make_model(spec: str) -> Model: ...   # "fake:scripted", "anthropic:<id>", "openai:<id>",
                                           # "ollama:<id>", "compat:<id>" (UPDRAFT_BASE_URL)
```

## act — `updraft.act` (src/updraft/act/)

```python
class DoubleTapDetector:        # Esc twice within window_s -> kill
    def __init__(self, window_s: float = 0.5, key: str = "escape",
                 clock: Callable[[], float] = time.monotonic): ...
    def press(self, key: str, t: float | None = None) -> bool: ...   # True when it fires
    triggered: bool

class TakeoverDetector:         # a user mouse move larger than threshold_px -> take control
    def __init__(self, threshold_px: int = 6): ...
    def on_mouse(self, x: float, y: float, synthetic: bool) -> bool: ...
    triggered: bool

class FakeScreen:               # implements Screen
    def __init__(self, frames: Sequence[Frame] | Callable[[], Frame]): ...
class FakeActuator:             # implements Actuator; records actions in .performed
    performed: list[Action]
class FakeInputMonitor:         # implements InputMonitor; drive it from tests
    def press_key(self, key: str, t: float | None = None) -> None: ...
    def move_mouse(self, x: float, y: float, synthetic: bool = False) -> None: ...
class FakePermissionProbe:      # implements PermissionProbe
    def __init__(self, statuses: Sequence[PermissionStatus] | None = None): ...

def make_live_backend() -> tuple[Screen, Actuator, InputMonitor, PermissionProbe]: ...
    # MAC-LIVE. On other OSes: raise RuntimeError("Live mode needs macOS ...")
def default_permission_probe() -> PermissionProbe: ...
    # macOS: the real probe. Elsewhere: statuses with granted=None and a plain fix line.
```

## overlay — `updraft.overlay` (src/updraft/overlay/)

```python
def render_marks(frame: Frame, decisions: Sequence[SafetyDecision],
                 theme: str = "dark") -> PIL.Image.Image: ...
    # A ring at each action target, numbered, color by risk, with a label pill.
class ImageOverlay:             # implements Overlay; writes <out_dir>/step-NN.png
    def __init__(self, out_dir: pathlib.Path): ...
    last_path: pathlib.Path | None
class NullOverlay: ...          # implements Overlay; does nothing
def make_live_overlay() -> Overlay: ...   # MAC-LIVE: a click-through window over the screen
```

## voice — `updraft.voice` (src/updraft/voice/)

```python
def classify_utterance(text: str, partial: bool = False) -> UserEvent: ...
    # "stop" / "wait" / "cancel" -> STOP; "actually ..." / "instead ..." / "no, ..." -> REDIRECT
    # else PARTIAL (partial=True) or FINAL
class ScriptedEvents:           # implements EventSource; event list is released by poll count
    def __init__(self, script: Sequence[tuple[int, UserEvent]]): ...
class TextEvents:               # implements EventSource; reads typed lines in a thread
    def __init__(self, stream: TextIO = sys.stdin): ...
class TranscriptEvents:         # implements EventSource; wraps a Transcriber
    def __init__(self, transcriber: "Transcriber"): ...
def make_live_voice() -> EventSource: ...  # MAC-LIVE: mic + speech-to-text
```

## cli and shots — `updraft.cli`, `updraft.shots` (src/updraft/cli/, src/updraft/shots/)

```
updraft run [--live] [--model SPEC] [--confirm each|risky] [--voice] [--max-steps N] TASK
updraft demo [--out DIR]          # offline, scripted fake model, writes DIR/demo.png (default runs/)
updraft doctor                    # permissions, keys, model spec, with plain fixes
updraft shot NAME [--theme dark|light] [--out DIR]   # renders app screens with fake data
```

```python
def main(argv: Sequence[str] | None = None) -> int: ...     # updraft.cli.main
class TerminalConfirmer: ...    # implements Confirmer; default answer is No
def render_desktop(width: int = 1440, height: int = 900, theme: str = "dark") -> PIL.Image.Image
    # updraft.shots.stage: a fixed fake desktop (menu bar, dock with Notes and Mail, a window)
DEMO_TARGETS: dict[str, Point]  # updraft.shots.stage: named points on that desktop
```

## release-files

`Makefile`, `scripts/install.sh`, `.github/workflows/ci.yml`, `CONTRIBUTING.md`,
`SECURITY.md`, `.env.example`, `LICENSE`, version pins in `pyproject.toml`.
