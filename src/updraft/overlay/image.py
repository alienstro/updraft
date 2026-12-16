"""Overlays that need no screen: write marked images, or do nothing."""

from __future__ import annotations

import pathlib
from typing import Sequence

from updraft.overlay.render import render_marks
from updraft.types import ActionKind, Frame, Mode, Risk, SafetyDecision


def step_view(decisions: Sequence[SafetyDecision]) -> tuple[list[SafetyDecision], str]:
    """The steps to draw for one show() call, and the card state. DONE is not a step."""
    steps = [d for d in decisions if d.action.kind != ActionKind.DONE]
    blocked = any(d.risk == Risk.BLOCKED for d in steps)
    return steps, "error" if blocked else "main"


class ImageOverlay:
    """Writes <out_dir>/step-01.png, step-02.png, ... one file per show().

    This overlay serves dry runs: call number N is plan step N.
    """

    def __init__(self, out_dir: pathlib.Path, theme: str = "dark", task: str = ""):
        self.out_dir = pathlib.Path(out_dir)
        self.theme = theme
        self.task = task
        self.last_path: pathlib.Path | None = None
        self._count = 0
        self._history: list[SafetyDecision] = []

    def show(self, frame: Frame, decisions: Sequence[SafetyDecision]) -> None:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self._count += 1
        path = self.out_dir / f"step-{self._count:02d}.png"
        steps, state = step_view(decisions)
        done = len(self._history)     # the earlier steps: listed in grey, without a ring
        self._history.extend(steps)
        render_marks(frame, self._history, self.theme, mode=Mode.DRY_RUN, task=self.task,
                     state=state, done=done).save(path, format="PNG")
        self.last_path = path

    def clear(self) -> None:
        return None


class NullOverlay:
    def show(self, frame: Frame, decisions: Sequence[SafetyDecision]) -> None:
        return None

    def clear(self) -> None:
        return None
