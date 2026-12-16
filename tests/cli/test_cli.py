import io
import types

import pytest
from PIL import Image

from updraft.cli.confirm import TerminalConfirmer
from updraft.cli.demo import demo_actions, run_demo
from updraft.cli.main import main
from updraft.imaging import frame_from_image
from updraft.shots.stage import render_desktop
from updraft.types import (ActionKind, EventKind, Risk, RunResult, SafetyDecision, Step, StopReason,
                           UserEvent)


def _decision():
    return SafetyDecision(demo_actions()[2], Risk.REVIEW, "sends a message")


def test_demo_actions_has_send_step():
    acts = demo_actions()
    assert acts[-1].kind == ActionKind.DONE
    assert any(a.kind == ActionKind.TYPE for a in acts)
    assert any(a.label == "Send button" for a in acts)


def test_demo_plan_is_three_boxed_steps_then_done():
    *steps, done = demo_actions()
    assert [a.kind for a in steps] == [ActionKind.CLICK, ActionKind.TYPE, ActionKind.CLICK]
    assert [a.box for a in steps] == [(191, 163, 46, 37), (321, 233, 621, 379), (845, 163, 103, 37)]
    for a in steps:
        x, y, w, h = a.box
        assert (a.target.x, a.target.y) == (x + w // 2, y + h // 2)
    assert done.kind == ActionKind.DONE


def test_run_demo_prints_plan_and_writes_png(fake_parts, tmp_path, capsys):
    assert run_demo(tmp_path) == 0
    out = capsys.readouterr().out
    assert "1. click New Note button at (" in out
    assert " review " in out and "Safety decisions" in out and "REVIEW" not in out
    assert "Review at step 3: waits for your yes" in out
    assert "review — fake decision" in out
    assert "send the checklist to the team" not in out
    saved = tmp_path / "demo.png"
    assert "Open it: open %s (macOS) or xdg-open %s (Linux)" % (saved, saved) in out
    assert "Nothing was clicked: dry run." in out
    assert (tmp_path / "demo.png").stat().st_size > 0


def test_main_demo(fake_parts, tmp_path):
    assert main(["demo", "--out", str(tmp_path)]) == 0
    assert (tmp_path / "demo.png").exists()


def test_confirmer_answers():
    for answer, want in [("y", True), ("YES", True), ("n", False), ("", False), ("maybe", False)]:
        out = io.StringIO()
        c = TerminalConfirmer(input_fn=lambda p, a=answer: a, output=out)
        assert c.confirm(_decision(), 4) is want
        assert "REVIEW" in out.getvalue() and "sends a message" in out.getvalue()


def test_confirmer_eof_and_interrupt():
    def eof(_):
        raise EOFError

    def intr(_):
        raise KeyboardInterrupt

    assert TerminalConfirmer(input_fn=eof, output=io.StringIO()).confirm(_decision(), 1) is False
    assert TerminalConfirmer(input_fn=intr, output=io.StringIO()).confirm(_decision(), 1) is False


def test_run_live_on_linux_exits_2(fake_parts, capsys):
    assert main(["run", "--live", "x"]) == 2
    err = capsys.readouterr().err
    assert "Live mode needs macOS" in err
    assert "Traceback" not in err


def test_run_dry_uses_fake_desktop(fake_parts, capsys):
    assert main(["run", "--model", "fake:scripted", "open Notes"]) == 0
    assert "Dry run" in capsys.readouterr().out


def test_a_new_task_during_the_run_reaches_the_overlay(fake_parts, monkeypatch):
    monkeypatch.setattr(fake_parts.act, "make_live_backend",
                        lambda: (screen, None, None, None))
    monkeypatch.setattr(fake_parts.voice, "TextEvents",
                        lambda: types.SimpleNamespace(read_answer=input))
    frame = frame_from_image(Image.new("RGB", (100, 100)))
    screen = types.SimpleNamespace(capture=lambda: frame)
    assert main(["run", "--live", "--model", "fake:scripted", "open Notes"]) == 0
    agent = fake_parts.core.Agent.last
    agent.on_event(UserEvent(EventKind.REDIRECT, "send the list"))
    assert agent.overlay.task == "send the list"
    agent.on_event(UserEvent(EventKind.STOP, "stop"))
    assert agent.overlay.task == "send the list"


@pytest.mark.parametrize("reason, last", [
    (StopReason.DONE, ["hold"]), (StopReason.BLOCKED, ["hold"]),
    (StopReason.ERROR, ["fail", "hold"]), (StopReason.DECLINED, [])])
def test_live_run_redraws_and_holds_the_final_card(fake_parts, monkeypatch, reason, last):
    frame = frame_from_image(Image.new("RGB", (100, 100)))
    screen = types.SimpleNamespace(capture=lambda: frame)
    monkeypatch.setattr(fake_parts.act, "make_live_backend", lambda: (screen, None, None, None))
    monkeypatch.setattr(fake_parts.voice, "TextEvents",
                        lambda: types.SimpleNamespace(read_answer=input))

    def run(agent, task):
        action = demo_actions()[0]
        agent.on_step(Step(1, action, SafetyDecision(action, Risk.SAFE, "x"), executed=True))
        return RunResult(task=task, mode=agent.mode, stop_reason=reason)

    monkeypatch.setattr(fake_parts.core.Agent, "run", run)
    main(["run", "--live", "--model", "fake:scripted", "open Notes"])
    assert fake_parts.core.Agent.last.overlay.calls == ["waiting", "busy", "busy"] + last


def test_demo_saves_one_frame_per_state(tmp_path):
    assert run_demo(tmp_path) == 0
    names = sorted(p.name for p in (tmp_path / "states").iterdir())
    assert names == ["busy.png", "confirm.png", "empty.png", "error.png", "main.png"]


def test_demo_confirm_frame_uses_the_typed_backdrop(tmp_path):
    assert run_demo(tmp_path) == 0
    note = (340, 240, 700, 560)     # inside the note body, clear of the card, key and ring
    typed = render_desktop(variant="typed").crop(note).tobytes()
    assert typed != render_desktop().crop(note).tobytes()
    with Image.open(tmp_path / "states" / "confirm.png") as image:
        assert image.crop(note).tobytes() == typed


@pytest.mark.parametrize("live", [False, True])
def test_missing_key_prints_what_to_do(fake_parts, monkeypatch, capsys, live):
    def missing(spec):
        raise RuntimeError("Missing ANTHROPIC_API_KEY: set the ANTHROPIC_API_KEY environment variable.")

    monkeypatch.setattr(fake_parts.core, "make_model", missing)
    if live:
        monkeypatch.setattr(fake_parts.act, "make_live_backend", lambda: (None, None, None, None))
    assert main(["run", "open Notes"] + (["--live"] if live else [])) == 2
    err = capsys.readouterr().err
    assert "Missing ANTHROPIC_API_KEY" in err
    assert "Set the key, or use a local model: --model ollama:llava" in err
    assert "Check setup: updraft doctor" in err


def test_missing_key_during_the_run_prints_what_to_do(monkeypatch, tmp_path, capsys):
    import updraft.act

    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(updraft.act.sys, "platform", "linux")
    assert main(["run", "--model", "anthropic:fake-model", "open Notes"]) == 2
    err = capsys.readouterr().err
    assert "Missing ANTHROPIC_API_KEY" in err and "Check setup: updraft doctor" in err


def test_doctor_hides_key_values(fake_parts, monkeypatch, capsys):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-fake-123456")
    monkeypatch.delenv("UPDRAFT_MODEL", raising=False)
    assert main(["doctor"]) == 0
    out = capsys.readouterr().out
    assert "sk-fake-123456" not in out
    assert "ANTHROPIC_API_KEY: set" in out
    assert "anthropic:claude-sonnet-5-5" in out
    assert "Screen Recording" in out


def test_dry_run_says_that_the_plan_repeats_a_step(fake_parts, monkeypatch, capsys):
    def run(agent, task):
        agent.repeated = True
        return RunResult(task=task, mode=agent.mode)

    monkeypatch.setattr(fake_parts.core.Agent, "run", run)
    assert main(["run", "--model", "fake:scripted", "open Notes"]) == 0
    out = capsys.readouterr().out
    assert "Stopped: the plan repeats a step. In a dry run the screen does not change." in out
    assert "Stopped: done" not in out
