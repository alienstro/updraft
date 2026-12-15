"""TranscriptEvents with growing partials: one command per utterance."""

from updraft.types import EventKind
from updraft.voice import TranscriptEvents, classify_utterance
from updraft.voice.transcriber import FakeTranscriber


def kinds(events):
    return [(e.kind, e.text) for e in events]


def test_growing_redirect_fires_once_with_the_full_text():
    t = FakeTranscriber([
        [("actually", False)],
        [("actually open", False)],
        [("actually open Mail and", False)],
        [("actually open Mail and write a note", True)],
    ])
    src = TranscriptEvents(t)
    out = []
    for _ in range(5):
        out += src.poll()
    assert kinds(out) == [(EventKind.REDIRECT, "open Mail and write a note")]


def test_stop_fires_once_on_the_first_partial():
    t = FakeTranscriber([
        [("stop", False)],
        [("stop stop", False)],
        [("stop stop now", True)],
    ])
    src = TranscriptEvents(t)
    first = src.poll()
    assert kinds(first) == [(EventKind.STOP, "")]
    assert src.poll() == [] and src.poll() == []


def test_stop_resets_after_the_final():
    t = FakeTranscriber([
        [("stop", True)],
        [("open Notes", False)],
        [("stop", True)],
    ])
    src = TranscriptEvents(t)
    out = [src.poll(), src.poll(), src.poll()]
    assert kinds(out[0]) == [(EventKind.STOP, "")]
    assert kinds(out[1]) == [(EventKind.PARTIAL, "open Notes")]
    assert kinds(out[2]) == [(EventKind.STOP, "")]


def test_plain_partials_still_flow_while_the_user_talks():
    t = FakeTranscriber([
        [("open", False)],
        [("open Notes", False)],
        [("open Notes and make a list", True)],
    ])
    src = TranscriptEvents(t)
    out = src.poll() + src.poll() + src.poll()
    assert [e.kind for e in out] == [EventKind.PARTIAL, EventKind.PARTIAL, EventKind.FINAL]
    assert out[-1].text == "open Notes and make a list"


def test_no_hyphen_word_is_not_a_redirect():
    assert classify_utterance("no-one is home").kind == EventKind.FINAL
    assert classify_utterance("no, open Mail").kind == EventKind.REDIRECT
    assert classify_utterance("no. open Mail").kind == EventKind.REDIRECT
