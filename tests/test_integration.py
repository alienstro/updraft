"""End-to-end checks across the parts, with the real modules (no stand-ins)."""

import io
import time

import pytest
from PIL import Image

from updraft.act import FakeActuator, FakeInputMonitor, FakeScreen
from updraft.cli.confirm import TerminalConfirmer
from updraft.cli.demo import demo_actions, run_demo
from updraft.cli.main import main
from updraft.core import Agent, SafetyPolicy, ScriptedModel
from updraft.imaging import frame_from_image
from updraft.overlay import NullOverlay
from updraft.overlay.style import palette_for
from updraft.shots.stage import render_desktop
from updraft.types import ActionKind, EventKind, Mode, Risk, StopReason
from updraft.voice import TextEvents


def test_real_policy_marks_the_demo_send_step_for_review():
    decisions = [SafetyPolicy(screen_size=(1440, 900)).decide(a) for a in demo_actions()]
    send = [d for d in decisions if "send" in d.action.label.lower()]
    assert send and all(d.risk == Risk.REVIEW for d in send)
    assert all(d.risk != Risk.BLOCKED for d in decisions)


def test_demo_end_to_end_prints_plan_and_writes_ring(tmp_path, capsys):
    assert run_demo(tmp_path) == 0
    out = capsys.readouterr().out
    assert "review" in out and "dry run" in out.lower()
    assert "safe — a new note gives the checklist a clean page" in out
    assert "review — The text has the word send." in out
    assert "review — The label has the word send." in out
    img = Image.open(tmp_path / "demo.png")
    assert img.size == (1440, 900)
    # The left edge of each of the three rings: safe, review, review.
    for point, risk in [((183, 181), Risk.SAFE), ((313, 414), Risk.REVIEW), ((837, 181), Risk.REVIEW)]:
        want = palette_for("dark").risk_color(risk)
        assert all(abs(a - b) <= 40 for a, b in zip(img.getpixel(point), want))
    assert sorted(p.name for p in (tmp_path / "steps").iterdir())[:3] == [
        "step-01.png", "step-02.png", "step-03.png"]


def test_text_events_hand_prompt_answers_to_the_confirmer():
    stream = io.StringIO("y\n")
    events = TextEvents(stream)
    time.sleep(0.05)
    assert events.read_answer() == "y"
    with pytest.raises(EOFError):
        events.read_answer()


def test_live_run_kill_switch_stops_before_any_action():
    frame = frame_from_image(render_desktop())
    monitor = FakeInputMonitor()
    monitor.press_key("escape", t=1.0)
    monitor.press_key("escape", t=1.2)
    actuator = FakeActuator()
    agent = Agent(model=ScriptedModel(demo_actions()), screen=FakeScreen(lambda: frame),
                  actuator=actuator, monitor=monitor,
                  confirmer=TerminalConfirmer(input_fn=lambda _p: "y"),
                  overlay=NullOverlay(), mode=Mode.LIVE)
    result = agent.run("open Notes")
    assert result.stop_reason == StopReason.KILLED
    assert actuator.performed == []


def test_click_outside_the_frame_is_blocked_without_a_given_size():
    from updraft.types import Action, Point

    frame = frame_from_image(render_desktop())  # 1440 x 900
    actuator = FakeActuator()
    agent = Agent(model=ScriptedModel([Action(ActionKind.CLICK, target=Point(5000, 10))]),
                  screen=FakeScreen(lambda: frame), actuator=actuator,
                  monitor=FakeInputMonitor(),
                  confirmer=TerminalConfirmer(input_fn=lambda _p: "y"),
                  overlay=NullOverlay(), mode=Mode.LIVE)
    result = agent.run("click far away")
    assert result.stop_reason == StopReason.BLOCKED
    assert actuator.performed == []


def test_live_run_off_mac_exits_2_with_plain_message(monkeypatch, capsys):
    import updraft.act

    monkeypatch.setattr(updraft.act.sys, "platform", "linux")
    assert main(["run", "--live", "open Notes"]) == 2
    assert "macOS" in capsys.readouterr().err
