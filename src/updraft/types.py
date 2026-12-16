"""Shared data types. This file is the fixed contract between the parts.

Do not change a field name or a signature here without the orchestrator. Parts may add
helpers in their own packages, never here.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


@dataclass(frozen=True)
class Point:
    """A screen point in pixels of the captured frame, origin top-left."""

    x: int
    y: int


class ActionKind(str, Enum):
    CLICK = "click"
    DOUBLE_CLICK = "double_click"
    TYPE = "type"            # type `text` into the focused field
    KEY = "key"              # press a key combo, `keys` such as ("cmd", "n")
    SCROLL = "scroll"        # scroll at `target` by `amount` lines (negative is up)
    OPEN_APP = "open_app"    # open the app named in `text`, such as "Notes"
    WAIT = "wait"            # wait `amount` milliseconds
    DONE = "done"            # the task is complete; `text` is a short summary


@dataclass(frozen=True)
class Action:
    """One step that the model proposes. Only the fields that fit `kind` are set."""

    kind: ActionKind
    target: Point | None = None
    text: str | None = None
    keys: tuple[str, ...] = ()
    amount: int = 0
    label: str = ""          # what the model thinks is at `target`, such as "Send button"
    reason: str = ""         # one line: why this step
    box: tuple[int, int, int, int] | None = None   # (x, y, w, h) of the thing at `target`


class Risk(str, Enum):
    SAFE = "safe"            # may run without a pause when the user chose --confirm risky
    REVIEW = "review"        # sends, deletes, buys, posts, submits: always pause for the user
    BLOCKED = "blocked"      # never runs (bad input, out of bounds, forbidden app)


@dataclass(frozen=True)
class SafetyDecision:
    action: Action
    risk: Risk
    reason: str              # plain words, printed to the user


class Mode(str, Enum):
    DRY_RUN = "dry_run"      # the default: plan, mark, never act
    LIVE = "live"            # act after the user confirms


class ConfirmPolicy(str, Enum):
    EACH = "each"            # the default in live mode: confirm every action
    RISKY = "risky"          # confirm only REVIEW actions


@dataclass(frozen=True)
class Frame:
    """One screen capture as PNG bytes."""

    width: int
    height: int
    png: bytes
    timestamp: float = 0.0


class EventKind(str, Enum):
    PARTIAL = "partial"      # the user is still talking; `text` is the task so far
    FINAL = "final"          # the user finished the sentence; `text` is the full task
    REDIRECT = "redirect"    # change of direction; `text` replaces the task
    STOP = "stop"            # stop now (voice "stop", text "stop", or the kill switch)


@dataclass(frozen=True)
class UserEvent:
    kind: EventKind
    text: str = ""


class StopReason(str, Enum):
    DONE = "done"                    # the model said DONE
    KILLED = "killed"                # Esc twice
    USER_TOOK_CONTROL = "user_took_control"  # the user moved the mouse
    USER_STOPPED = "user_stopped"    # a STOP event
    DECLINED = "declined"            # the user said no at a confirmation
    BLOCKED = "blocked"              # the safety policy blocked an action
    MAX_STEPS = "max_steps"
    ERROR = "error"


@dataclass
class Step:
    index: int
    action: Action
    decision: SafetyDecision
    executed: bool = False
    note: str = ""           # such as "dry run", "confirmed", "declined"


@dataclass
class RunResult:
    task: str
    mode: Mode
    steps: list[Step] = field(default_factory=list)
    stop_reason: StopReason = StopReason.DONE
    error: str = ""


@dataclass(frozen=True)
class PermissionStatus:
    name: str                # "Screen Recording", "Accessibility" or "Microphone"
    granted: bool | None     # None: unknown (not macOS, or the check failed)
    fix: str                 # one plain sentence that tells the user how to grant it


def is_missing_key(message: str) -> bool:
    """True when an error message says that a model API key is not set."""
    return "Missing " in message and "_API_KEY" in message
