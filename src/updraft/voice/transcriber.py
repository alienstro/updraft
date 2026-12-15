"""Transcribers and the event source that wraps them."""

from __future__ import annotations

from typing import Protocol, Sequence, runtime_checkable

import re

from updraft.types import EventKind, UserEvent
from updraft.voice.intent import classify_utterance

# A partial that starts like a redirect ("actually", "no, ...") is held until the final text.
_REDIRECT_LEAD = re.compile(
    r"^[\W_]*(?:actually|instead|change(?:\s+of(?:\s+plan)?)?|no)\b", re.IGNORECASE
)


def _looks_like_redirect(text: str) -> bool:
    return bool(_REDIRECT_LEAD.match(text))


@runtime_checkable
class Transcriber(Protocol):
    def updates(self) -> list[tuple[str, bool]]:
        """(text, is_final) pairs since the last call. Never blocks."""
        ...

    def close(self) -> None: ...


class FakeTranscriber:
    """Releases one batch of updates per call to `updates()`."""

    def __init__(self, script: Sequence[Sequence[tuple[str, bool]]]):
        self._batches = [list(b) for b in script]
        self._i = 0
        self.closed = False

    def updates(self) -> list[tuple[str, bool]]:
        if self._i >= len(self._batches):
            return []
        batch = self._batches[self._i]
        self._i += 1
        return batch

    def close(self) -> None:
        self.closed = True


class TranscriptEvents:
    """Turns transcriber updates into events, one command per utterance.

    A transcriber reports the same utterance many times as it grows. STOP fires as soon as
    it is heard (even on a partial), once per utterance. REDIRECT fires only on the final
    text, so the new task is never cut short. Both reset when the utterance ends.
    """

    def __init__(self, transcriber: Transcriber):
        self._transcriber = transcriber
        self._stopped = False  # STOP already sent for the current utterance

    def poll(self) -> list[UserEvent]:
        events: list[UserEvent] = []
        for text, is_final in self._transcriber.updates():
            if text.strip():
                event = classify_utterance(text, partial=not is_final)
                if event.kind == EventKind.STOP:
                    if not self._stopped:
                        events.append(event)
                        self._stopped = True
                elif self._stopped:
                    pass  # the rest of an utterance that already stopped the run
                elif event.kind == EventKind.REDIRECT and not is_final:
                    pass  # wait for the final text of the redirect
                elif is_final or not _looks_like_redirect(text):
                    events.append(event)
            if is_final:
                self._stopped = False
        return events

    def close(self) -> None:
        self._transcriber.close()
