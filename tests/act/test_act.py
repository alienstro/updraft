import pytest

import updraft.act as act
from updraft.act import (DoubleTapDetector, FakeActuator, FakeInputMonitor, FakePermissionProbe,
                         FakeScreen, TakeoverDetector, default_permission_probe, make_live_backend)
from updraft.act.keys import KEY_CODES
from updraft.interfaces import Actuator, InputMonitor, PermissionProbe, Screen
from updraft.types import Action, ActionKind, Frame


def test_double_tap_within_window():
    d = DoubleTapDetector(window_s=0.5)
    assert not d.press("escape", 0.0)
    assert d.press("escape", 0.3)
    assert d.triggered


def test_double_tap_outside_window():
    d = DoubleTapDetector(window_s=0.5)
    d.press("escape", 0.0)
    assert not d.press("escape", 0.9)
    assert not d.triggered
    assert d.press("escape", 1.2)


def test_other_key_resets():
    d = DoubleTapDetector()
    d.press("escape", 0.0)
    d.press("a", 0.1)
    assert not d.press("escape", 0.2)
    assert not d.triggered


def test_stays_triggered():
    d = DoubleTapDetector()
    d.press("escape", 0.0)
    d.press("escape", 0.1)
    d.press("a", 5.0)
    assert d.triggered


def test_injected_clock():
    now = [0.0]
    d = DoubleTapDetector(clock=lambda: now[0])
    d.press("escape")
    now[0] = 0.2
    assert d.press("escape")


def test_takeover_ignores_synthetic_and_jitter():
    t = TakeoverDetector(threshold_px=6)
    t.on_mouse(100, 100, False)
    t.on_mouse(900, 900, True)
    t.on_mouse(103, 102, False)
    assert not t.triggered
    assert t.on_mouse(120, 100, False)
    assert t.triggered


def test_fakes_implement_protocols():
    frame = Frame(1, 1, b"x")
    assert isinstance(FakeScreen([frame]), Screen)
    assert isinstance(FakeActuator(), Actuator)
    assert isinstance(FakeInputMonitor(), InputMonitor)
    assert isinstance(FakePermissionProbe(), PermissionProbe)


def test_fake_screen_and_actuator():
    f1, f2 = Frame(1, 1, b"a"), Frame(1, 1, b"b")
    s = FakeScreen([f1, f2])
    assert [s.capture(), s.capture(), s.capture()] == [f1, f2, f2]
    assert FakeScreen(lambda: f1).capture() is f1
    a = FakeActuator()
    one = Action(ActionKind.WAIT, amount=1)
    a.perform(one)
    assert a.performed == [one]


def test_monitor_kill_and_takeover():
    m = FakeInputMonitor()
    m.start()
    m.press_key("escape", 0.0)
    assert not m.kill_requested()
    m.press_key("escape", 0.2)
    assert m.kill_requested()
    m.move_mouse(0, 0)
    m.move_mouse(50, 0, synthetic=True)
    assert not m.user_took_control()
    m.move_mouse(50, 0)
    assert m.user_took_control()


def test_live_backend_raises_on_linux(monkeypatch):
    monkeypatch.setattr(act.sys, "platform", "linux")
    with pytest.raises(RuntimeError, match="macOS"):
        make_live_backend()


def test_default_probe_unknown_on_linux(monkeypatch):
    monkeypatch.setattr(act.sys, "platform", "linux")
    statuses = default_permission_probe().check()
    assert {s.name for s in statuses} == {"Screen Recording", "Accessibility", "Microphone"}
    assert all(s.granted is None for s in statuses)
    assert all(s.fix == "Live mode needs macOS 14 or later." for s in statuses)


def test_macos_imports_without_pyobjc():
    import updraft.act.macos as m

    import sys

    assert "Quartz" not in sys.modules
    assert m.MacActuator and m.MacScreen
    with pytest.raises(ValueError):
        m.MacActuator()._open_app("Notes; rm -rf /")
    with pytest.raises(ValueError):
        m.MacActuator()._open_app("-a")
    assert KEY_CODES["delete"] == 117 and KEY_CODES["backspace"] == 51


class _T:
    kCGEventKeyDown = 10
    kCGEventMouseMoved = 5
    kCGEventTapDisabledByTimeout = 0xFFFFFFFE
    kCGEventTapDisabledByUserInput = 0xFFFFFFFF


def _tap(etype, key="a", loc=(0, 0), synth=False, kill=None, take=None):
    from updraft.act.macos import handle_tap_event

    kill = kill or DoubleTapDetector()
    take = take or TakeoverDetector()
    r = handle_tap_event(etype, _T, lambda: key, lambda: loc, lambda: synth, kill, take)
    return r, kill, take


def test_tap_reenables_on_disable():
    assert _tap(_T.kCGEventTapDisabledByTimeout)[0] is True
    assert _tap(_T.kCGEventTapDisabledByUserInput)[0] is True
    assert _tap(_T.kCGEventKeyDown)[0] is False


def test_tap_feeds_detectors_and_skips_synthetic():
    kill = DoubleTapDetector(window_s=10)
    _tap(_T.kCGEventKeyDown, "escape", kill=kill, synth=True)
    _tap(_T.kCGEventKeyDown, "escape", kill=kill, synth=True)
    assert not kill.triggered
    _tap(_T.kCGEventKeyDown, "escape", kill=kill)
    _tap(_T.kCGEventKeyDown, "escape", kill=kill)
    assert kill.triggered
    take = TakeoverDetector(threshold_px=6)
    _tap(_T.kCGEventMouseMoved, loc=(10, 10), take=take)
    _tap(_T.kCGEventMouseMoved, loc=(500, 500), synth=True, take=take)
    assert not take.triggered
    _tap(_T.kCGEventMouseMoved, loc=(60, 10), take=take)
    assert take.triggered


def test_key_codes():
    names = list("az09") + ["return", "enter", "tab", "space", "escape", "delete", "backspace",
                            "up", "down", "left", "right", "cmd", "shift", "option", "ctrl", "fn"]
    names += ["f" + str(i) for i in range(1, 13)]
    for k in names:
        assert k in KEY_CODES
