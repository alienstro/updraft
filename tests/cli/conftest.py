"""Stand-ins for the parts that are built elsewhere (core, act, overlay, voice)."""

import sys
import types

import pytest
from PIL import ImageDraw

from updraft.imaging import image_from_frame
from updraft.types import (ActionKind, ConfirmPolicy, Mode, PermissionStatus, Risk, RunResult,
                           SafetyDecision, Step)


class FakeAgent:
    last = None

    def __init__(self, model, screen, actuator, monitor, confirmer, overlay, events=None,
                 mode=Mode.DRY_RUN, confirm_policy=ConfirmPolicy.EACH, policy=None,
                 max_steps=20, on_step=None, on_event=None):
        self.model, self.screen, self.overlay, self.mode = model, screen, overlay, mode
        self.on_step = on_step
        self.events = events
        self.on_event = on_event
        FakeAgent.last = self

    def run(self, task):
        frame = self.screen.capture()
        result = RunResult(task=task, mode=self.mode)
        for i, a in enumerate(self.model.actions, 1):
            risk = Risk.REVIEW if a.label == "Send button" else Risk.SAFE
            d = SafetyDecision(a, risk, "fake decision")
            step = Step(i, a, d, note="dry run")
            result.steps.append(step)
            if self.on_step:
                self.on_step(step)
            if a.kind == ActionKind.DONE:
                break
        self.overlay.show(frame, [s.decision for s in result.steps])
        return result


class FakeScreen:
    def __init__(self, frames):
        self.frames = frames

    def capture(self):
        return self.frames()


class FakeOverlay:
    def __init__(self, out_dir=None, theme="dark", task="", sample=False):
        self.out_dir = out_dir
        self.calls = []

    def show(self, frame, decisions):
        pass

    def waiting(self):
        self.calls.append("waiting")

    def busy(self):
        self.calls.append("busy")

    def fail(self, message):
        self.calls.append("fail")

    def hold(self):
        self.calls.append("hold")

    def clear(self):
        pass


class Scripted:
    def __init__(self, actions, name="fake:scripted"):
        self.actions, self.name = list(actions), name


def _render_marks(frame, decisions, theme="dark", **options):
    img = image_from_frame(frame)
    d = ImageDraw.Draw(img)
    for dec in decisions:
        if dec.action.target:
            p = dec.action.target
            d.ellipse([p.x - 20, p.y - 20, p.x + 20, p.y + 20], outline=(255, 0, 0), width=4)
    return img


def _make_model(spec):
    if ":" not in spec:
        raise ValueError("bad model spec")
    return Scripted([], spec)


def _live_backend():
    raise RuntimeError("Live mode needs macOS (this is Linux).")


@pytest.fixture
def fake_parts(monkeypatch):
    core = types.ModuleType("updraft.core")
    core.Agent, core.ScriptedModel, core.make_model = FakeAgent, Scripted, _make_model

    act = types.ModuleType("updraft.act")
    act.FakeScreen = FakeScreen
    act.FakeActuator = lambda: types.SimpleNamespace(performed=[])
    act.FakeInputMonitor = lambda: types.SimpleNamespace()
    act.make_live_backend = _live_backend
    probe = types.SimpleNamespace(check=lambda: [
        PermissionStatus("Screen Recording", None, "Open System Settings, then Privacy.")])
    act.default_permission_probe = lambda: probe

    overlay = types.ModuleType("updraft.overlay")
    overlay.ImageOverlay = FakeOverlay
    overlay.make_live_overlay = lambda **kwargs: FakeOverlay()
    overlay.render_marks = _render_marks

    voice = types.ModuleType("updraft.voice")
    voice.TextEvents = lambda: "text-events"
    voice.make_live_voice = lambda: "live-voice"

    for name, mod in [("core", core), ("act", act), ("overlay", overlay), ("voice", voice)]:
        monkeypatch.setitem(sys.modules, "updraft." + name, mod)
    return types.SimpleNamespace(core=core, act=act, overlay=overlay, voice=voice)
