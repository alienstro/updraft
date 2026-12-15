import io
import json
import time
import wave

import pytest

from updraft.types import EventKind, UserEvent
from updraft.voice import (FakeTranscriber, ScriptedEvents, TextEvents,
                           TranscriptEvents, classify_utterance, make_live_voice)
from updraft.voice.stt import HttpSpeechToText, wav_bytes


@pytest.mark.parametrize("t", ["stop", "Stop!", "wait", "Cancel.", "hold on", "Never mind",
                               "stop that now", "wait, not yet"])
def test_stop(t):
    assert classify_utterance(t).kind == EventKind.STOP


@pytest.mark.parametrize("t,rest", [("actually open Mail", "open Mail"),
                                    ("Instead, open Notes.", "open Notes."),
                                    ("No, open Mail", "open Mail"),
                                    ("Change of plan: open Mail", "open Mail")])
def test_redirect(t, rest):
    assert classify_utterance(t) == UserEvent(EventKind.REDIRECT, rest)


def test_plain():
    assert classify_utterance("open Notes", partial=True).kind == EventKind.PARTIAL
    assert classify_utterance("open Notes").kind == EventKind.FINAL
    assert classify_utterance("now open Notes").kind == EventKind.FINAL


def test_scripted():
    ev = UserEvent(EventKind.STOP)
    s = ScriptedEvents([(2, ev)])
    assert s.poll() == [] and s.poll() == []
    assert s.poll() == [ev]
    assert s.poll() == []


def test_text_events():
    t = TextEvents(io.StringIO("open Notes\n\nstop\n"))
    got = []
    for _ in range(200):
        got += t.poll()
        if len(got) >= 2:
            break
        time.sleep(0.01)
    t.close()
    assert [e.kind for e in got] == [EventKind.FINAL, EventKind.STOP]


def test_transcript_events():
    ft = FakeTranscriber([[("open No", False)], [("open Notes", True)],
                          [("actually open Mail", True)]])
    te = TranscriptEvents(ft)
    assert te.poll() == [UserEvent(EventKind.PARTIAL, "open No")]
    assert te.poll() == [UserEvent(EventKind.FINAL, "open Notes")]
    assert te.poll() == [UserEvent(EventKind.REDIRECT, "open Mail")]
    te.close()
    assert ft.closed


def test_stt_request(monkeypatch):
    monkeypatch.setenv("UPDRAFT_STT_BASE_URL", "http://example.test/v1/")
    monkeypatch.setenv("UPDRAFT_STT_API_KEY", "sk-fake")
    seen = {}

    def transport(url, headers, body):
        seen.update(url=url, headers=headers, body=body)
        return json.dumps({"text": " hello "}).encode()

    assert HttpSpeechToText(transport).transcribe(b"RIFFdata") == "hello"
    assert seen["url"] == "http://example.test/v1/audio/transcriptions"
    assert seen["headers"]["Authorization"] == "Bearer sk-fake"
    ctype = seen["headers"]["Content-Type"]
    assert ctype.startswith("multipart/form-data; boundary=")
    boundary = ctype.split("boundary=")[1].encode()
    body = seen["body"]
    assert body.count(b"--" + boundary) == 4
    assert b'name="model"' in body and b'filename="chunk.wav"' in body
    assert b"RIFFdata" in body and body.endswith(b"--" + boundary + b"--\r\n")


def test_stt_no_key(monkeypatch):
    for k in ("UPDRAFT_STT_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    with pytest.raises(RuntimeError):
        HttpSpeechToText(lambda *a: b"").transcribe(b"x")


def test_wav_header():
    data = wav_bytes(b"\x00\x00" * 160, 16000)
    assert data[:4] == b"RIFF" and data[8:12] == b"WAVE"
    with wave.open(io.BytesIO(data)) as w:
        assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, 16000)
        assert w.getnframes() == 160


def test_live_voice_raises_off_mac(monkeypatch):
    monkeypatch.setattr("sys.platform", "linux")
    with pytest.raises(RuntimeError):
        make_live_voice()
