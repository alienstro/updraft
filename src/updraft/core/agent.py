"""The agent loop: watch, ask the model, decide, show, confirm, act."""

from __future__ import annotations

from typing import Callable

from updraft.core.safety import SafetyPolicy
from updraft.interfaces import (Actuator, Confirmer, EventSource, InputMonitor, Model,
                                Overlay, Screen)
from updraft.types import (Action, ActionKind, ConfirmPolicy, EventKind, Mode, Risk, RunResult,
                           Step, StopReason, UserEvent)


def _same_step(a: Action, b: Action) -> bool:
    """True when two actions do the same thing. The model's label and reason can differ."""
    return (a.kind, a.target, a.text, a.keys, a.amount) == (
        b.kind, b.target, b.text, b.keys, b.amount)


class Agent:
    def __init__(self, model: Model, screen: Screen, actuator: Actuator,
                 monitor: InputMonitor, confirmer: Confirmer, overlay: Overlay,
                 events: EventSource | None = None, mode: Mode = Mode.DRY_RUN,
                 confirm_policy: ConfirmPolicy = ConfirmPolicy.EACH,
                 policy: SafetyPolicy | None = None, max_steps: int = 20,
                 on_step: Callable[[Step], None] | None = None,
                 on_event: Callable[[UserEvent], None] | None = None):
        self.model = model
        self.screen = screen
        self.actuator = actuator
        self.monitor = monitor
        self.confirmer = confirmer
        self.overlay = overlay
        self.events = events
        self.mode = mode
        self.confirm_policy = confirm_policy
        self.policy = policy or SafetyPolicy()
        self._size_from_frame = self.policy.screen_size is None
        self.max_steps = max_steps
        self.on_step = on_step
        self.on_event = on_event
        self.repeated = False   # True when a dry run stops on a repeated step

    def run(self, task: str) -> RunResult:
        result = RunResult(task=task, mode=self.mode)
        self.repeated = False
        self.model.dry_run = self.mode == Mode.DRY_RUN
        self.monitor.start()
        try:
            self._loop(task, result)
        except Exception as e:  # model, screen or actuator failure
            result.stop_reason = StopReason.ERROR
            result.error = f"{type(e).__name__}: {e}"
        finally:
            self.monitor.stop()
        return result

    def _emit(self, result: RunResult, step: Step) -> None:
        result.steps.append(step)
        if self.on_step:
            self.on_step(step)

    def _loop(self, task: str, result: RunResult) -> None:
        for index in range(1, self.max_steps + 1):
            if self.events is not None:
                for ev in self.events.poll():
                    if self.on_event:
                        self.on_event(ev)
                    if ev.kind == EventKind.STOP:
                        result.stop_reason = StopReason.USER_STOPPED
                        return
                    if ev.text:
                        task = ev.text
                        result.task = task
            if self.monitor.kill_requested():
                result.stop_reason = StopReason.KILLED
                return
            if self.monitor.user_took_control():
                result.stop_reason = StopReason.USER_TOOK_CONTROL
                return

            frame = self.screen.capture()
            action = self.model.next_action(task, frame, list(result.steps))
            if (self.mode == Mode.DRY_RUN and result.steps
                    and _same_step(action, result.steps[-1].action)):
                # The screen does not change in a dry run, so the model cannot go on.
                self.repeated = True
                result.stop_reason = StopReason.DONE
                return
            if self._size_from_frame:
                # No size given: block targets outside the frame that the model saw.
                self.policy.screen_size = (frame.width, frame.height)
            decision = self.policy.decide(action)
            self.overlay.show(frame, [decision])
            step = Step(index=index, action=action, decision=decision)

            if action.kind == ActionKind.DONE:
                step.note = "done"
                self._emit(result, step)
                result.stop_reason = StopReason.DONE
                return
            if decision.risk == Risk.BLOCKED:
                step.note = "blocked"
                self._emit(result, step)
                result.stop_reason = StopReason.BLOCKED
                return
            if self.mode == Mode.DRY_RUN:
                step.note = "dry run"
                self._emit(result, step)
                continue

            need = (self.confirm_policy == ConfirmPolicy.EACH
                    or decision.risk == Risk.REVIEW)
            if need and not self.confirmer.confirm(decision, index):
                step.note = "declined"
                self._emit(result, step)
                result.stop_reason = StopReason.DECLINED
                return
            if self.monitor.kill_requested():
                step.note = "killed before acting"
                self._emit(result, step)
                result.stop_reason = StopReason.KILLED
                return
            self.actuator.perform(action)
            step.executed = True
            step.note = "confirmed" if need else "done without asking"
            self._emit(result, step)
        result.stop_reason = StopReason.MAX_STEPS
