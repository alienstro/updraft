"""Stand-ins for the parts that core does not import."""

from __future__ import annotations

import pytest

from updraft.types import Action, ActionKind, Frame, Point


class StubScreen:
    def __init__(self):
        self.captures = 0

    def capture(self) -> Frame:
        self.captures += 1
        return Frame(width=100, height=80, png=b"\x89PNG-fake", timestamp=float(self.captures))


class StubActuator:
    def __init__(self, monitor=None, kill_on_perform=False):
        self.performed: list[Action] = []

    def perform(self, action: Action) -> None:
        self.performed.append(action)


class StubMonitor:
    def __init__(self):
        self.started = 0
        self.stopped = 0
        self.kill = False
        self.took = False
        self.kill_after_calls: int | None = None
        self.kill_calls = 0

    def start(self) -> None:
        self.started += 1

    def stop(self) -> None:
        self.stopped += 1

    def kill_requested(self) -> bool:
        self.kill_calls += 1
        if self.kill_after_calls is not None and self.kill_calls > self.kill_after_calls:
            return True
        return self.kill

    def user_took_control(self) -> bool:
        return self.took


class StubConfirmer:
    def __init__(self, answers=True):
        self.answers = answers
        self.asked: list = []

    def confirm(self, decision, step_index: int) -> bool:
        self.asked.append((decision, step_index))
        return self.answers


class StubOverlay:
    def __init__(self):
        self.shown: list = []

    def show(self, frame, decisions) -> None:
        self.shown.append((frame, list(decisions)))

    def clear(self) -> None:
        pass


class StubEvents:
    """Releases one list of events per poll call."""

    def __init__(self, batches):
        self.batches = list(batches)

    def poll(self):
        return self.batches.pop(0) if self.batches else []

    def close(self) -> None:
        pass


class RaisingModel:
    name = "fake:raising"

    def next_action(self, task, frame, history):
        raise RuntimeError("model is down")


def click(x=10, y=10, label="Next button", reason="press it"):
    return Action(ActionKind.CLICK, target=Point(x, y), label=label, reason=reason)


@pytest.fixture
def parts():
    class P:
        pass

    p = P()
    p.screen = StubScreen()
    p.actuator = StubActuator()
    p.monitor = StubMonitor()
    p.confirmer = StubConfirmer()
    p.overlay = StubOverlay()
    return p
