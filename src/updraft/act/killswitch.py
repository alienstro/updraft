"""The Esc-twice kill switch."""

from __future__ import annotations

import time
from typing import Callable


class DoubleTapDetector:
    """Fires when `key` is pressed twice within `window_s`. Any other key resets it."""

    def __init__(self, window_s: float = 0.5, key: str = "escape",
                 clock: Callable[[], float] = time.monotonic):
        self.window_s = window_s
        self.key = key.lower()
        self._clock = clock
        self._last: float | None = None
        self.triggered = False

    def press(self, key: str, t: float | None = None) -> bool:
        """Feed one key-down. Returns True when the kill fires (and after it fired)."""
        if self.triggered:
            return True
        now = self._clock() if t is None else t
        if key.lower() != self.key:
            self._last = None
            return False
        if self._last is not None and 0 <= now - self._last <= self.window_s:
            self.triggered = True
            return True
        self._last = now
        return False
