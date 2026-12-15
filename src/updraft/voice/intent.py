"""Classify one utterance as STOP, REDIRECT, PARTIAL or FINAL."""

from __future__ import annotations

import re

from updraft.types import EventKind, UserEvent

_STOP = re.compile(r"^[\W_]*(stop|wait|cancel|hold\s+on|never\s*mind)\b", re.IGNORECASE)
_REDIRECT = re.compile(
    r"^[\W_]*(?:(?:actually|instead|change\s+of\s+plan)\b|no\s*(?:,|[.:;!?\-–—](?=\s)))"
    r"[\s,.:;!?\-–—]*(.*)$",
    re.IGNORECASE | re.DOTALL,
)


def classify_utterance(text: str, partial: bool = False) -> UserEvent:
    if _STOP.match(text):
        return UserEvent(EventKind.STOP, "")
    m = _REDIRECT.match(text)
    if m and m.group(1).strip(" \t\r\n,.:;!?-–—_"):
        return UserEvent(EventKind.REDIRECT, m.group(1).strip())
    kind = EventKind.PARTIAL if partial else EventKind.FINAL
    return UserEvent(kind, text.strip())
