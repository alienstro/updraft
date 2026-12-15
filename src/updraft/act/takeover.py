"""Detects that the user grabbed the mouse."""

from __future__ import annotations

import math


class TakeoverDetector:
    """Fires when a user (non-synthetic) move is over `threshold_px` from the first user position."""

    def __init__(self, threshold_px: int = 6):
        self.threshold_px = threshold_px
        self._origin: tuple[float, float] | None = None
        self.triggered = False

    def on_mouse(self, x: float, y: float, synthetic: bool) -> bool:
        if synthetic:
            return self.triggered
        if self._origin is None:
            self._origin = (x, y)
            return self.triggered
        if math.hypot(x - self._origin[0], y - self._origin[1]) > self.threshold_px:
            self.triggered = True
        return self.triggered
