import array
import io
import sys
import time

import pytest

from updraft.types import EventKind
from updraft.voice import TextEvents, classify_utterance
from updraft.voice.macos import Chunker, JobRunner


@pytest.mark.parametrize(
    "t", ["no problem, open Mail", "no idea", "nobody home", "actually", "Actually,"]
)
def test_not_redirect(t):
    assert classify_utterance(t).kind is not EventKind.REDIRECT


def test_no_comma_redirect():
    ev = classify_utterance("No, open Mail")
    assert ev.kind is EventKind.REDIRECT and ev.text == "open Mail"


def test_text_events_default_stdin(monkeypatch):
    monkeypatch.setattr(sys, "stdin", io.StringIO("stop\n"))
    te = TextEvents()
    evs = []
    for _ in range(100):
        evs = te.poll()
        if evs:
            break
        time.sleep(0.02)
    te.close()
    assert evs and evs[0].kind is EventKind.STOP


def _blk(loud):
    vals = [3000 if i % 2 else -3000 for i in range(1600)] if loud else [0] * 1600
    return array.array("h", vals).tobytes()


def test_chunker_partials_preroll_final():
    c = Chunker()
    jobs = []
    for _ in range(5):
        jobs += c.feed(_blk(False))
    assert jobs == []
    for _ in range(25):  # 2.5 s of speech
        jobs += c.feed(_blk(True))
    assert [j[0] for j in jobs] == ["partial", "partial"]
    assert len(jobs[1][2]) > len(jobs[0][2])  # the buffer grows
    for _ in range(8):  # 0.8 s of silence
        jobs += c.feed(_blk(False))
    assert jobs[-1][0] == "final"
    # pre-roll (3 blocks) + 25 speech + 8 silence blocks, 3200 bytes each
    assert len(jobs[-1][2]) == (3 + 25 + 8) * 3200
    assert c.chunk_id == 1


def test_job_runner_partial_final_and_errors():
    out = []
    calls = []

    def tr(wav):
        calls.append(1)
        if len(calls) == 1:
            raise RuntimeError("network down")
        return "hello world"

    r = JobRunner(tr, lambda t, f: out.append((t, f)))
    r.run(("partial", 0, b"\0\0" * 10))
    assert out == [] and "network down" in r.last_error
    r.run(("partial", 0, b"\0\0" * 10))
    r.run(("final", 0, b"\0\0" * 10))
    r.run(("partial", 0, b"\0\0" * 10))  # stale, skipped
    assert out == [("hello world", False), ("hello world", True)]
