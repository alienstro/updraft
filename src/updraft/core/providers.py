"""Thin urllib clients for model vendors. No SDKs. Keys are read at call time."""

from __future__ import annotations

import base64
import json
import os
import urllib.request
from typing import Callable, Sequence

from updraft.core.fake import ScriptedModel
from updraft.core.prompt import SYSTEM_PROMPT, parse_action, user_text
from updraft.interfaces import Model
from updraft.types import Action, Frame, Step

TIMEOUT_S = 60
# transport(url, headers, payload, timeout) -> parsed JSON response
Transport = Callable[[str, dict, dict, float], dict]

VENDORS = ("fake", "anthropic", "openai", "ollama", "compat")


def urllib_transport(url: str, headers: dict, payload: dict, timeout: float) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"content-type": "application/json", **headers},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        return json.loads(resp.read().decode())


def _need(var: str) -> str:
    v = os.environ.get(var, "")
    if not v:
        raise RuntimeError(f"Missing {var}: set the {var} environment variable.")
    return v


def _b64(frame: Frame) -> str:
    return base64.b64encode(frame.png).decode()


class AnthropicModel:
    dry_run = False   # the agent sets this before a run

    def __init__(self, model_id: str, transport: Transport | None = None):
        self.name = f"anthropic:{model_id}"
        self.model_id = model_id
        self.transport = transport or urllib_transport

    def next_action(self, task: str, frame: Frame, history: Sequence[Step]) -> Action:
        key = _need("ANTHROPIC_API_KEY")
        payload = {
            "model": self.model_id,
            "max_tokens": 1024,
            "system": SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                             "data": _b64(frame)}},
                {"type": "text", "text": user_text(task, history, self.dry_run)},
            ]}],
        }
        headers = {"x-api-key": key, "anthropic-version": "2023-06-01"}
        data = self.transport("https://api.anthropic.com/v1/messages", headers, payload,
                              TIMEOUT_S)
        text = "".join(b.get("text", "") for b in data.get("content", [])
                       if b.get("type") == "text")
        return parse_action(text)


class OpenAICompatModel:
    dry_run = False   # the agent sets this before a run

    def __init__(self, name: str, model_id: str, base_url: "str | Callable[[], str]",
                 key_var: str | None, transport: Transport | None = None):
        self.name = name
        self.model_id = model_id
        self._base_url = base_url
        self.key_var = key_var
        self.transport = transport or urllib_transport

    def next_action(self, task: str, frame: Frame, history: Sequence[Step]) -> Action:
        headers: dict = {}
        if self.key_var:
            headers["authorization"] = "Bearer " + _need(self.key_var)
        base = self._base_url() if callable(self._base_url) else self._base_url
        payload = {
            "model": self.model_id,
            "max_tokens": 1024,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": [
                    {"type": "text", "text": user_text(task, history, self.dry_run)},
                    {"type": "image_url",
                     "image_url": {"url": "data:image/png;base64," + _b64(frame)}},
                ]},
            ],
        }
        data = self.transport(base.rstrip("/") + "/chat/completions", headers, payload,
                              TIMEOUT_S)
        try:
            text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise ValueError("unexpected reply from the model server") from None
        return parse_action(text or "")


def _compat_base() -> str:
    return _need("UPDRAFT_BASE_URL")


def make_model(spec: str, transport: Transport | None = None) -> Model:
    vendor, _, model_id = spec.partition(":")
    if vendor == "fake":
        return ScriptedModel([])
    if vendor not in VENDORS or not model_id:
        raise ValueError(
            f"Unknown model spec {spec!r}. Use vendor:model with one of: "
            + ", ".join(VENDORS) + ".")
    if vendor == "anthropic":
        return AnthropicModel(model_id, transport)
    if vendor == "openai":
        return OpenAICompatModel(spec, model_id, "https://api.openai.com/v1",
                                 "OPENAI_API_KEY", transport)
    if vendor == "ollama":
        return OpenAICompatModel(spec, model_id, "http://localhost:11434/v1", None, transport)
    return OpenAICompatModel(spec, model_id, _compat_base, "UPDRAFT_API_KEY", transport)
