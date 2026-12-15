"""An event source that releases scripted events by poll count."""

from __future__ import annotations

from typing import Sequence

from updraft.types import UserEvent


class ScriptedEvents:
    def __init__(self, script: Sequence[tuple[int, UserEvent]]):
        self._script = sorted(script, key=lambda item: item[0])
        self._calls = 0

    def poll(self) -> list[UserEvent]:
        n = self._calls
        self._calls += 1
        return [event for at, event in self._script if at == n]

    def close(self) -> None:
        pass
