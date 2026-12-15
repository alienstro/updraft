"""The safety policy: decides if an action is safe, needs review, or is blocked."""

from __future__ import annotations

import re

from updraft.types import Action, ActionKind, Risk, SafetyDecision

_WORDS = [
    "send", "delete", "remove", "erase", "trash", "buy", "purchase", "pay", "checkout",
    "order", "submit", "post", "publish", "share", "transfer", "sign out", "uninstall",
]
_REVIEW_RE = re.compile(
    r"(?<![A-Za-z0-9])(" + "|".join(w.replace(" ", r"\s+") for w in _WORDS) + r")(?![A-Za-z0-9])",
    re.IGNORECASE,
)
_APP_RE = re.compile(r"^[A-Za-z0-9 ._-]{1,64}$")
_MODS = {"cmd", "command", "ctrl", "control", "alt", "option", "opt", "shift", "fn"}
_NAMED = {
    "return", "enter", "tab", "space", "escape", "esc", "delete", "backspace", "up", "down",
    "left", "right", "home", "end", "pageup", "pagedown",
} | {f"f{i}" for i in range(1, 21)}
_MAX_TEXT = 2000


def _known_key(k: str) -> bool:
    k = k.lower()
    if k in _MODS or k in _NAMED:
        return True
    return len(k) == 1 and k.isprintable() and not k.isspace()


class SafetyPolicy:
    def __init__(self, screen_size: tuple[int, int] | None = None):
        self.screen_size = screen_size

    def decide(self, action: Action) -> SafetyDecision:
        blocked = self._blocked(action)
        if blocked:
            return SafetyDecision(action, Risk.BLOCKED, blocked)
        review = self._review(action)
        if review:
            return SafetyDecision(action, Risk.REVIEW, review)
        return SafetyDecision(action, Risk.SAFE, "This step looks routine.")

    def _blocked(self, a: Action) -> str:
        if a.target is not None and self.screen_size is not None:
            w, h = self.screen_size
            if not (0 <= a.target.x < w and 0 <= a.target.y < h):
                return f"The target ({a.target.x}, {a.target.y}) is outside the {w}x{h} screen."
        if a.kind in (ActionKind.CLICK, ActionKind.DOUBLE_CLICK) and a.target is None:
            return "The click has no target."
        if a.kind == ActionKind.TYPE:
            t = a.text or ""
            if len(t) > _MAX_TEXT:
                return f"The text to type is over {_MAX_TEXT} characters."
            if any((ord(c) < 32 and c not in "\n\t") or ord(c) == 127 for c in t):
                return "The text to type has control characters."
        if a.kind == ActionKind.OPEN_APP and not _APP_RE.match(a.text or ""):
            return "The app name is empty or has characters that are not allowed."
        if a.kind == ActionKind.KEY:
            if not a.keys:
                return "The key action has no keys."
            bad = [k for k in a.keys if not _known_key(k)]
            if bad:
                return f"Unknown key name: {bad[0]!r}."
        return ""

    def _review(self, a: Action) -> str:
        for field_name, value in (("label", a.label), ("reason", a.reason), ("text", a.text or "")):
            m = _REVIEW_RE.search(value)
            if m:
                return f'The {field_name} mentions "{m.group(1).lower()}", so you should check it first.'
        if a.kind == ActionKind.KEY:
            ks = {k.lower() for k in a.keys}
            if ks & {"return", "enter"}:
                return "Pressing Return can send or submit something, so you should check it first."
            if ks & {"cmd", "command"} and ks & {"delete", "backspace"}:
                return "Cmd+Delete can remove items, so you should check it first."
        return ""
