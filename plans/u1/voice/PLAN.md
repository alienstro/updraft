# voice: spoken and typed input as events, so the user can interrupt and change direction

## Context
Updraft is an open-source macOS computer-use agent that works with any model. The user speaks
or types a task; the agent starts while the user still talks, and the user can interrupt by
voice or text ("stop", "actually, open Mail instead"). Dry run is the default.
Read `docs/CONTRACT.md` first, then `src/updraft/types.py` and `src/updraft/interfaces.py`.
These files and `src/updraft/imaging.py` are fixed: do not edit them.
This part owns `src/updraft/voice/` and `tests/voice/`. It exports from
`src/updraft/voice/__init__.py`: `classify_utterance`, `ScriptedEvents`, `TextEvents`,
`TranscriptEvents`, `Transcriber`, `make_live_voice`, with the signatures in `docs/CONTRACT.md`.
Do not import other parts (core, act, overlay, cli); they are built at the same time.
Put every macOS call in `src/updraft/voice/macos.py`, import optional packages
(`sounddevice`, pyobjc) lazily inside functions, and mark each live class or function with
`# MAC-LIVE: checked by hand on a Mac`. `import updraft.voice` must work on Linux.
Setup: `python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'`.

## Tasks (8 at most)
1. `voice/intent.py` — `classify_utterance(text, partial=False)`: STOP for "stop", "wait",
   "cancel", "hold on", "never mind" as the whole utterance or its start; REDIRECT for
   "actually ...", "instead ...", "no, ...", "change of plan ..." with the rest as the new task
   (strip the lead word and punctuation); empty text after stripping is ignored by callers;
   else PARTIAL when `partial` else FINAL. Case and punctuation insensitive.
2. `voice/scripted.py` — `ScriptedEvents(script)`: each `(n, event)` is released on the n-th
   call to `poll()` (0-based), so tests and the demo can script interrupts.
3. `voice/text.py` — `TextEvents(stream)`: a daemon thread reads lines into a thread-safe
   queue; `poll()` drains it without blocking and classifies each non-empty line as final;
   `close()` stops the thread.
4. `voice/transcriber.py` — a `Transcriber` Protocol (`def updates(self) -> list[tuple[str,
   bool]]` returning `(text, is_final)` pairs since the last call, non-blocking; `close()`),
   `FakeTranscriber(script)` for tests, and `TranscriptEvents(transcriber)` that turns updates
   into events with `classify_utterance`.
5. `voice/stt.py` — `HttpSpeechToText`: posts a WAV chunk to an OpenAI-compatible
   `/audio/transcriptions` endpoint with `urllib.request` and multipart form data (base URL and
   key from `UPDRAFT_STT_BASE_URL` / `UPDRAFT_STT_API_KEY`, else `OPENAI_API_KEY` and the
   public default), with an injected transport for tests. Keys are read at call time and never
   logged. Plus `wav_bytes(samples: bytes, rate: int) -> bytes` with the `wave` module.
6. `voice/macos.py` (MAC-LIVE) — `MacMicTranscriber`: records 16 kHz mono with `sounddevice`
   in a background thread, cuts chunks on ~0.8 s of silence (simple RMS threshold), sends each
   chunk to `HttpSpeechToText`, and reports the growing text as partial and the chunk end as
   final. `make_live_voice()` returns `TranscriptEvents(MacMicTranscriber())` on macOS and
   raises `RuntimeError` with a plain message elsewhere.
7. Tests in `tests/voice/`: each intent rule; ScriptedEvents timing; TextEvents with an
   `io.StringIO` stream; TranscriptEvents with FakeTranscriber (partial then final then
   "actually open Mail" -> REDIRECT "open Mail"); multipart body shape and auth header with a
   mock transport; `wav_bytes` header; `make_live_voice` raises on Linux.

## Done when
- The user can interrupt and change direction by voice or text: STOP and REDIRECT events come
  out of both the typed and the transcribed paths (tested with fakes).
- Done list 5: `tests/voice` passes offline.

## Check
`.venv/bin/python -m pytest tests/voice -q`

## Do not touch
`src/updraft/core/`, `src/updraft/act/`, `src/updraft/overlay/`, `src/updraft/cli/`,
`src/updraft/shots/`, `tests/` outside `tests/voice/`, `Makefile`, `scripts/`, `.github/`,
`pyproject.toml`, `src/updraft/types.py`, `src/updraft/interfaces.py`, `src/updraft/imaging.py`.

## Fix
The existing files are your earlier work; keep them and fix these review FAIL points:
- `voice/macos.py` — emit growing partial text: while the user speaks, transcribe the growing
  buffer about every 1 s and report `(text, False)`; at the chunk end report `(text, True)`.
  Put the chunking/partial timing logic in a pure helper that tests can drive with fake
  samples and a fake transcribe function, and test it.
- `voice/macos.py` — never block the mic read loop on HTTP: hand chunks to a worker thread
  through a queue and keep reading. Keep a ~0.3 s pre-roll so the first syllable is kept.
- `voice/macos.py` — catch errors per chunk (network, HTTP, missing key): record the error
  where the caller can read it (such as a `last_error` attribute) and keep recording.
- `voice/intent.py` — "no" is a REDIRECT only when a comma or other punctuation follows it
  ("no, open Mail"); "no problem, open Mail" and "no idea" are not. A REDIRECT with nothing
  after the lead word ("actually") is not a REDIRECT. Add tests for these cases.
- `voice/text.py` — resolve the default `sys.stdin` inside `__init__`, not at definition.
