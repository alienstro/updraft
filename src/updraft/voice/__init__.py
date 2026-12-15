"""voice: spoken and typed user input as events. Owned by the voice part."""

from updraft.voice.intent import classify_utterance
from updraft.voice.macos import make_live_voice
from updraft.voice.scripted import ScriptedEvents
from updraft.voice.text import TextEvents
from updraft.voice.transcriber import FakeTranscriber, Transcriber, TranscriptEvents

__all__ = [
    "classify_utterance", "ScriptedEvents", "TextEvents", "TranscriptEvents",
    "Transcriber", "FakeTranscriber", "make_live_voice",
]
