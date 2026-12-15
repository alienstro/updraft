"""macOS microphone input. Every live call is here."""

from __future__ import annotations

import array
import collections
import math
import queue
import sys
import threading
from typing import TYPE_CHECKING, Callable

from updraft.voice.stt import HttpSpeechToText, wav_bytes
from updraft.voice.transcriber import TranscriptEvents

if TYPE_CHECKING:
    from updraft.interfaces import EventSource

RATE = 16000
BLOCK = 1600  # 0.1 s
SILENCE_S = 0.8
RMS_THRESHOLD = 500.0
MAX_CHUNK_S = 15.0
PREROLL_S = 0.3
PARTIAL_S = 1.0


def _rms(data: bytes) -> float:
    samples = array.array("h", data)
    if not samples:
        return 0.0
    return math.sqrt(sum(s * s for s in samples) / len(samples))


Job = tuple[str, int, bytes]  # (kind "partial"|"final", chunk id, pcm)


class Chunker:
    """Pure chunking logic: feed 0.1 s blocks, get jobs back.

    Keeps a ~0.3 s pre-roll so the first syllable is kept, asks for a partial
    transcription of the growing buffer about every PARTIAL_S of speech, and ends
    the chunk after SILENCE_S of quiet (or MAX_CHUNK_S).
    """

    def __init__(self, rate: int = RATE, threshold: float = RMS_THRESHOLD):
        self._rate = rate
        self._threshold = threshold
        self._preroll: collections.deque[bytes] = collections.deque(
            maxlen=max(1, round(PREROLL_S * rate / BLOCK))
        )
        self._chunk = bytearray()
        self._spoke = False
        self._silent = 0.0
        self._since_partial = 0.0
        self.chunk_id = 0

    def feed(self, data: bytes) -> list[Job]:
        dt = len(data) / 2 / self._rate
        loud = _rms(data) >= self._threshold
        if not self._spoke:
            if not loud:
                self._preroll.append(data)
                return []
            self._spoke = True
            for old in self._preroll:
                self._chunk += old
            self._preroll.clear()
        self._chunk += data
        self._silent = 0.0 if loud else self._silent + dt
        self._since_partial += dt
        too_long = len(self._chunk) / 2 / self._rate >= MAX_CHUNK_S
        if self._silent >= SILENCE_S - 1e-9 or too_long:
            job: Job = ("final", self.chunk_id, bytes(self._chunk))
            self.chunk_id += 1
            self._chunk = bytearray()
            self._spoke = False
            self._silent = 0.0
            self._since_partial = 0.0
            return [job]
        if self._since_partial >= PARTIAL_S - 1e-9:
            self._since_partial = 0.0
            return [("partial", self.chunk_id, bytes(self._chunk))]
        return []


class JobRunner:
    """Turns jobs into (text, is_final) updates. Never raises; errors go to last_error."""

    def __init__(
        self,
        transcribe: Callable[[bytes], str],
        emit: Callable[[str, bool], None],
        rate: int = RATE,
    ):
        self._transcribe = transcribe  # wav bytes -> text
        self._emit = emit
        self._rate = rate
        self.last_error: str | None = None
        self._done_id = -1

    def run(self, job: Job) -> None:
        kind, cid, pcm = job
        if kind == "partial" and cid <= self._done_id:
            return  # the final for this chunk is already handled
        try:
            text = self._transcribe(wav_bytes(pcm, self._rate))
        except Exception as exc:  # noqa: BLE001
            self.last_error = f"{type(exc).__name__}: {exc}"
            text = ""
        if kind == "final":
            self._done_id = cid
        if text.strip():
            self._emit(text, kind == "final")


# MAC-LIVE: checked by hand on a Mac
class MacMicTranscriber:
    def __init__(self, stt: HttpSpeechToText | None = None):
        self._stt = stt or HttpSpeechToText()
        self._lock = threading.Lock()
        self._pending: list[tuple[str, bool]] = []
        self._jobs: queue.Queue[Job | None] = queue.Queue()
        self._stop = threading.Event()
        self._runner = JobRunner(self._stt.transcribe, self._emit)
        self.last_error: str | None = None
        self._worker = threading.Thread(target=self._work, daemon=True)
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._worker.start()
        self._thread.start()

    def updates(self) -> list[tuple[str, bool]]:
        with self._lock:
            out, self._pending = self._pending, []
        return out

    def close(self) -> None:
        self._stop.set()
        self._jobs.put(None)

    def _emit(self, text: str, final: bool) -> None:
        with self._lock:
            self._pending.append((text, final))

    def _work(self) -> None:
        while True:
            job = self._jobs.get()
            if job is None or self._stop.is_set():
                return
            self._runner.run(job)
            if self._runner.last_error:
                self.last_error = self._runner.last_error

    def _run(self) -> None:
        import sounddevice  # noqa: PLC0415

        chunker = Chunker()
        try:
            with sounddevice.RawInputStream(
                samplerate=RATE, channels=1, dtype="int16", blocksize=BLOCK
            ) as stream:
                while not self._stop.is_set():
                    data, _ = stream.read(BLOCK)
                    for job in chunker.feed(bytes(data)):
                        self._jobs.put(job)  # never block the read loop on HTTP
        except Exception as exc:  # noqa: BLE001
            self.last_error = f"microphone stopped: {exc}"
            print(f"updraft voice: microphone stopped: {exc}", file=sys.stderr)


# MAC-LIVE: checked by hand on a Mac
def make_live_voice() -> "EventSource":
    if sys.platform != "darwin":
        raise RuntimeError("Voice input needs macOS with a microphone. Use typed input instead.")
    return TranscriptEvents(MacMicTranscriber())
