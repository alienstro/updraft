import base64
import json

import pytest

from updraft.core import ScriptedModel, make_model
from updraft.core.prompt import SYSTEM_PROMPT, parse_action
from updraft.types import Action, ActionKind, Frame, Point

FRAME = Frame(width=10, height=10, png=b"PNGDATA")
REPLY = '{"kind": "click", "x": 3, "y": 4, "label": "OK", "reason": "go"}'


def test_parse_bare_and_fenced():
    a = parse_action(REPLY)
    assert a.kind == ActionKind.CLICK and a.target == Point(3, 4) and a.label == "OK"
    b = parse_action("```json\n" + REPLY + "\n```")
    assert b == a
    k = parse_action('{"kind": "key", "keys": ["cmd", "n"]}')
    assert k.keys == ("cmd", "n")


@pytest.mark.parametrize("bad", ["", "hello", "[1]", '{"kind": "fly"}', "I will click.\n" + REPLY,
                                 '{"kind": "key", "keys": "cmd"}', '{"kind": "click", "x": "a", "y": 1}'])
def test_parse_errors(bad):
    with pytest.raises(ValueError):
        parse_action(bad)


def test_prompt_mentions_json():
    assert "JSON" in SYSTEM_PROMPT


def test_scripted_model():
    m = make_model("fake:scripted")
    assert m.name == "fake:scripted"
    assert m.next_action("t", FRAME, []).kind == ActionKind.DONE
    s = ScriptedModel([Action(ActionKind.WAIT, amount=5)])
    assert s.next_action("t", FRAME, []).kind == ActionKind.WAIT
    assert s.next_action("t", FRAME, []).kind == ActionKind.DONE


class Mock:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def __call__(self, url, headers, payload, timeout):
        self.calls.append((url, headers, payload, timeout))
        return self.response


def test_anthropic(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-fake")
    t = Mock({"content": [{"type": "text", "text": REPLY}]})
    m = make_model("anthropic:claude-x", t)
    a = m.next_action("open notes", FRAME, [])
    assert a.kind == ActionKind.CLICK
    url, headers, payload, timeout = t.calls[0]
    assert url == "https://api.anthropic.com/v1/messages"
    assert headers["x-api-key"] == "sk-fake" and timeout == 60
    assert payload["model"] == "claude-x"
    img = payload["messages"][0]["content"][0]
    assert base64.b64decode(img["source"]["data"]) == b"PNGDATA"
    assert "open notes" in json.dumps(payload["messages"])


def test_anthropic_missing_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    m = make_model("anthropic:claude-x", Mock({}))
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        m.next_action("t", FRAME, [])


OPENAI_REPLY = {"choices": [{"message": {"content": REPLY}}]}


def test_openai(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-oa")
    t = Mock(OPENAI_REPLY)
    m = make_model("openai:gpt-x", t)
    assert m.next_action("t", FRAME, []).kind == ActionKind.CLICK
    url, headers, payload, _ = t.calls[0]
    assert url == "https://api.openai.com/v1/chat/completions"
    assert headers["authorization"] == "Bearer sk-oa"
    assert payload["model"] == "gpt-x"
    parts = payload["messages"][1]["content"]
    assert parts[1]["image_url"]["url"].startswith("data:image/png;base64,")


def test_openai_missing_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        make_model("openai:gpt-x", Mock({})).next_action("t", FRAME, [])


def test_ollama_no_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    t = Mock(OPENAI_REPLY)
    make_model("ollama:llava", t).next_action("t", FRAME, [])
    url, headers, _, _ = t.calls[0]
    assert url == "http://localhost:11434/v1/chat/completions"
    assert "authorization" not in headers


def test_compat(monkeypatch):
    monkeypatch.setenv("UPDRAFT_BASE_URL", "http://example.test/v1/")
    monkeypatch.setenv("UPDRAFT_API_KEY", "k-compat")
    t = Mock(OPENAI_REPLY)
    make_model("compat:m", t).next_action("t", FRAME, [])
    url, headers, _, _ = t.calls[0]
    assert url == "http://example.test/v1/chat/completions"
    assert headers["authorization"] == "Bearer k-compat"


def test_compat_missing(monkeypatch):
    monkeypatch.delenv("UPDRAFT_BASE_URL", raising=False)
    monkeypatch.setenv("UPDRAFT_API_KEY", "k")
    with pytest.raises(RuntimeError, match="UPDRAFT_BASE_URL"):
        make_model("compat:m", Mock({})).next_action("t", FRAME, [])
    monkeypatch.setenv("UPDRAFT_BASE_URL", "http://x/v1")
    monkeypatch.delenv("UPDRAFT_API_KEY")
    with pytest.raises(RuntimeError, match="UPDRAFT_API_KEY"):
        make_model("compat:m", Mock({})).next_action("t", FRAME, [])


def test_unknown_vendor():
    with pytest.raises(ValueError) as e:
        make_model("bogus:x")
    for v in ("anthropic", "openai", "ollama", "compat", "fake"):
        assert v in str(e.value)


@pytest.mark.parametrize("spec, var, response", [
    ("anthropic:claude-x", "ANTHROPIC_API_KEY", {"content": [{"type": "text", "text": REPLY}]}),
    ("openai:gpt-x", "OPENAI_API_KEY", {"choices": [{"message": {"content": REPLY}}]}),
])
@pytest.mark.parametrize("dry_run", [True, False])
def test_dry_run_prompt_line(monkeypatch, spec, var, response, dry_run):
    monkeypatch.setenv(var, "sk-fake")
    t = Mock(response)
    m = make_model(spec, t)
    m.dry_run = dry_run
    m.next_action("open notes", FRAME, [])
    sent = json.dumps(t.calls[0][2])
    assert ("This is a dry run" in sent) is dry_run
    assert ("screen does not change between steps" in sent) is dry_run
