"""Typed lines as events.

TextEvents is the only reader of its stream. A confirmation prompt must not call `input()`
on the same stream, or the reader thread and the prompt race for the user's answer. Pass
`read_answer` to the confirmer instead: a line typed while a prompt waits is the answer;
any other line is an event ("stop", "actually ...").
"""

from __future__ import annotations

import queue
import sys
import threading
from typing import TextIO

from updraft.types import UserEvent
from updraft.voice.intent import classify_utterance

_EOF = None  # put on the queue when the stream ends


class TextEvents:
    def __init__(self, stream: TextIO | None = None):
        self._stream = stream if stream is not None else sys.stdin
        self._queue: queue.Queue[str | None] = queue.Queue()
        self._closed = threading.Event()
        self._eof = False
        self._thread = threading.Thread(target=self._read, daemon=True)
        self._thread.start()

    def _read(self) -> None:
        try:
            for line in self._stream:
                if self._closed.is_set():
                    break
                self._queue.put(line)
        except (ValueError, OSError):
            pass
        finally:
            self._queue.put(_EOF)

    def poll(self) -> list[UserEvent]:
        events: list[UserEvent] = []
        while True:
            try:
                line = self._queue.get_nowait()
            except queue.Empty:
                break
            if line is _EOF:
                self._eof = True
                continue
            if line.strip():
                events.append(classify_utterance(line.strip(), partial=False))
        return events

    def read_answer(self, prompt: str = "") -> str:
        """Block for the next typed line, for a confirmation prompt. EOFError at the end."""
        if prompt:
            print(prompt, end="", flush=True)
        if self._eof:
            raise EOFError
        line = self._queue.get()
        if line is _EOF:
            self._eof = True
            raise EOFError
        return line.rstrip("\n")

    def close(self) -> None:
        self._closed.set()
