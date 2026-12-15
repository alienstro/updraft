"""Shared interfaces (Protocols). This file is the fixed contract between the parts.

Every macOS call sits behind one of these interfaces. Each part ships a fake for the
interfaces it owns, and all tests run with fakes on any OS.
"""

from __future__ import annotations

from typing import Protocol, Sequence, runtime_checkable

from updraft.types import Action, Frame, PermissionStatus, SafetyDecision, Step, UserEvent


@runtime_checkable
class Model(Protocol):
    """Owned by core. Turns the task, the screen and the history into the next action."""

    name: str  # "vendor:model", such as "fake:scripted" or "anthropic:claude-sonnet-5-5"

    def next_action(self, task: str, frame: Frame, history: Sequence[Step]) -> Action: ...


@runtime_checkable
class Screen(Protocol):
    """Owned by act. Captures the screen."""

    def capture(self) -> Frame: ...


@runtime_checkable
class Actuator(Protocol):
    """Owned by act. Performs one action on the machine. Called only in LIVE mode."""

    def perform(self, action: Action) -> None: ...


@runtime_checkable
class InputMonitor(Protocol):
    """Owned by act. Watches the user's own input while a run is active."""

    def start(self) -> None: ...

    def stop(self) -> None: ...

    def kill_requested(self) -> bool:
        """True once Esc was pressed twice within the double-tap window. Stays True."""
        ...

    def user_took_control(self) -> bool:
        """True once the user moved the mouse (not a move that the actuator made)."""
        ...


@runtime_checkable
class Confirmer(Protocol):
    """Owned by cli. Asks the user to approve one action. Returns True for yes."""

    def confirm(self, decision: SafetyDecision, step_index: int) -> bool: ...


@runtime_checkable
class Overlay(Protocol):
    """Owned by overlay. Shows the marks where the agent will act."""

    def show(self, frame: Frame, decisions: Sequence[SafetyDecision]) -> None: ...

    def clear(self) -> None: ...


@runtime_checkable
class EventSource(Protocol):
    """Owned by voice. User input (voice or typed) as events. Never blocks."""

    def poll(self) -> list[UserEvent]: ...

    def close(self) -> None: ...


@runtime_checkable
class PermissionProbe(Protocol):
    """Owned by act. Reports the macOS permissions that a live run needs."""

    def check(self) -> list[PermissionStatus]: ...
