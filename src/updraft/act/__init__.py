"""act: screen capture, input, kill switch and permissions. Owned by the act part."""

from __future__ import annotations

import sys

from updraft.act.fakes import FakeActuator, FakeInputMonitor, FakePermissionProbe, FakeScreen
from updraft.act.keys import KEY_CODES
from updraft.act.killswitch import DoubleTapDetector
from updraft.act.takeover import TakeoverDetector
from updraft.interfaces import Actuator, InputMonitor, PermissionProbe, Screen
from updraft.types import PermissionStatus

__all__ = [
    "DoubleTapDetector", "TakeoverDetector", "FakeScreen", "FakeActuator",
    "FakeInputMonitor", "FakePermissionProbe", "make_live_backend",
    "default_permission_probe", "KEY_CODES",
]

_NEEDS_MAC = "Live mode needs macOS 14 or later."


def make_live_backend() -> tuple[Screen, Actuator, InputMonitor, PermissionProbe]:
    # MAC-LIVE: checked by hand on a Mac
    if sys.platform != "darwin":
        raise RuntimeError(_NEEDS_MAC)
    from updraft.act.macos import MacActuator, MacInputMonitor, MacPermissionProbe, MacScreen

    return MacScreen(), MacActuator(), MacInputMonitor(), MacPermissionProbe()


def default_permission_probe() -> PermissionProbe:
    if sys.platform == "darwin":
        from updraft.act.macos import MacPermissionProbe

        return MacPermissionProbe()
    names = ("Screen Recording", "Accessibility", "Microphone")
    return FakePermissionProbe([PermissionStatus(n, None, _NEEDS_MAC) for n in names])
