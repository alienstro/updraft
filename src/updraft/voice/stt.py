"""Speech to text over an OpenAI-compatible /audio/transcriptions endpoint."""

from __future__ import annotations

import io
import json
import os
import urllib.request
import uuid
import wave
from typing import Callable

DEFAULT_BASE_URL = "https://api.openai.com/v1"

# transport(url, headers, body) -> response bytes
Transport = Callable[[str, dict[str, str], bytes], bytes]


def wav_bytes(samples: bytes, rate: int) -> bytes:
    """Wrap 16-bit mono PCM samples in a WAV container."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples)
    return buf.getvalue()


def _urllib_transport(url: str, headers: dict[str, str], body: bytes) -> bytes:
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310
        return resp.read()


def multipart(fields: dict[str, str], filename: str, content: bytes,
              content_type: str, boundary: str) -> bytes:
    out = io.BytesIO()
    for name, value in fields.items():
        out.write(f"--{boundary}\r\n".encode())
        out.write(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode())
        out.write(value.encode() + b"\r\n")
    out.write(f"--{boundary}\r\n".encode())
    out.write(
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'.encode()
    )
    out.write(f"Content-Type: {content_type}\r\n\r\n".encode())
    out.write(content + b"\r\n")
    out.write(f"--{boundary}--\r\n".encode())
    return out.getvalue()


class HttpSpeechToText:
    def __init__(self, transport: Transport | None = None, model: str = "whisper-1"):
        self._transport = transport or _urllib_transport
        self._model = model

    def transcribe(self, wav: bytes) -> str:
        base = (os.environ.get("UPDRAFT_STT_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        key = os.environ.get("UPDRAFT_STT_API_KEY") or os.environ.get("OPENAI_API_KEY", "")
        if not key:
            raise RuntimeError(
                "No speech-to-text key. Set UPDRAFT_STT_API_KEY or OPENAI_API_KEY."
            )
        boundary = "updraft" + uuid.uuid4().hex
        body = multipart(
            {"model": self._model, "response_format": "json"},
            "chunk.wav", wav, "audio/wav", boundary,
        )
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        }
        raw = self._transport(f"{base}/audio/transcriptions", headers, body)
        return str(json.loads(raw).get("text", "")).strip()
