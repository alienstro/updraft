"""A scripted model for tests and the offline demo."""

from __future__ import annotations

from typing import Sequence

from updraft.types import Action, ActionKind, Frame, Step


class ScriptedModel:
    """Returns the scripted actions in order, then DONE."""

    def __init__(self, actions: Sequence[Action], name: str = "fake:scripted"):
        self.name = name
        self._actions = list(actions)
        self._i = 0
        self.seen_tasks: list[str] = []

    def next_action(self, task: str, frame: Frame, history: Sequence[Step]) -> Action:
        self.seen_tasks.append(task)
        if self._i < len(self._actions):
            a = self._actions[self._i]
            self._i += 1
            return a
        return Action(ActionKind.DONE, text="done", reason="script finished")
