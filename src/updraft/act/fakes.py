"""Fakes for the act interfaces. All tests use these."""

from __future__ import annotations

from typing import Callable, Sequence

from updraft.act.killswitch import DoubleTapDetector
from updraft.act.takeover import TakeoverDetector
from updraft.types import Action, Frame, PermissionStatus


class FakeScreen:
    def __init__(self, frames: Sequence[Frame] | Callable[[], Frame]):
        self._frames = frames
        self._i = 0

    def capture(self) -> Frame:
        if callable(self._frames):
            return self._frames()
        if not self._frames:
            raise RuntimeError("FakeScreen has no frames")
        frame = self._frames[min(self._i, len(self._frames) - 1)]
        self._i += 1
        return frame


class FakeActuator:
    def __init__(self) -> None:
        self.performed: list[Action] = []

    def perform(self, action: Action) -> None:
        self.performed.append(action)


class FakeInputMonitor:
    def __init__(self, window_s: float = 0.5, threshold_px: int = 6):
        self._kill = DoubleTapDetector(window_s=window_s)
        self._takeover = TakeoverDetector(threshold_px=threshold_px)
        self.running = False

    def start(self) -> None:
        self.running = True

    def stop(self) -> None:
        self.running = False

    def kill_requested(self) -> bool:
        return self._kill.triggered

    def user_took_control(self) -> bool:
        return self._takeover.triggered

    def press_key(self, key: str, t: float | None = None) -> None:
        self._kill.press(key, t)

    def move_mouse(self, x: float, y: float, synthetic: bool = False) -> None:
        self._takeover.on_mouse(x, y, synthetic)


class FakePermissionProbe:
    def __init__(self, statuses: Sequence[PermissionStatus] | None = None):
        if statuses is None:
            statuses = [
                PermissionStatus("Screen Recording", True, "Already granted."),
                PermissionStatus("Accessibility", True, "Already granted."),
                PermissionStatus("Microphone", True, "Already granted."),
            ]
        self._statuses = list(statuses)

    def check(self) -> list[PermissionStatus]:
        return list(self._statuses)
