import io

from updraft.cli.confirm import TerminalConfirmer
from updraft.cli.demo import demo_actions, run_demo
from updraft.cli.main import main
from updraft.types import ActionKind, Risk, SafetyDecision


def _decision():
    return SafetyDecision(demo_actions()[3], Risk.REVIEW, "sends a message")


def test_demo_actions_has_send_step():
    acts = demo_actions()
    assert acts[-1].kind == ActionKind.DONE
    assert any(a.kind == ActionKind.TYPE for a in acts)
    assert any(a.label == "Send button" for a in acts)


def test_run_demo_prints_plan_and_writes_png(fake_parts, tmp_path, capsys):
    assert run_demo(tmp_path) == 0
    out = capsys.readouterr().out
    assert "1. click Notes icon at (" in out
    assert "REVIEW" in out and "Safety decisions" in out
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


def test_doctor_hides_key_values(fake_parts, monkeypatch, capsys):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-fake-123456")
    monkeypatch.delenv("UPDRAFT_MODEL", raising=False)
    assert main(["doctor"]) == 0
    out = capsys.readouterr().out
    assert "sk-fake-123456" not in out
    assert "ANTHROPIC_API_KEY: set" in out
    assert "anthropic:claude-sonnet-5-5" in out
    assert "Screen Recording" in out
