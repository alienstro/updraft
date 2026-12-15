"""Overlays that need no screen: write marked images, or do nothing."""

from __future__ import annotations

import pathlib
from typing import Sequence

from updraft.overlay.render import render_marks
from updraft.types import Frame, SafetyDecision


class ImageOverlay:
    """Writes <out_dir>/step-01.png, step-02.png, ... one file per show()."""

    def __init__(self, out_dir: pathlib.Path, theme: str = "dark"):
        self.out_dir = pathlib.Path(out_dir)
        self.theme = theme
        self.last_path: pathlib.Path | None = None
        self._count = 0

    def show(self, frame: Frame, decisions: Sequence[SafetyDecision]) -> None:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self._count += 1
        path = self.out_dir / f"step-{self._count:02d}.png"
        render_marks(frame, decisions, self.theme).save(path, format="PNG")
        self.last_path = path

    def clear(self) -> None:
        return None


class NullOverlay:
    def show(self, frame: Frame, decisions: Sequence[SafetyDecision]) -> None:
        return None

    def clear(self) -> None:
        return None
