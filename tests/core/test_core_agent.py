from conftest import RaisingModel, StubEvents, click

from updraft.core import Agent, ScriptedModel
from updraft.types import (Action, ActionKind, ConfirmPolicy, EventKind, Mode, Risk,
                           StopReason, UserEvent)


def make(parts, actions, **kw):
    model = kw.pop("model", None) or ScriptedModel(actions)
    return Agent(model, parts.screen, parts.actuator, parts.monitor, parts.confirmer,
                 parts.overlay, **kw), model


def test_dry_run_never_acts(parts):
    agent, _ = make(parts, [click(), click(label="Next")])
    r = agent.run("do it")
    assert r.stop_reason == StopReason.DONE
    assert parts.actuator.performed == []
    assert parts.confirmer.asked == []
    assert [s.note for s in r.steps][:2] == ["dry run", "dry run"]
    assert len(parts.overlay.shown) == 3
    assert parts.monitor.started == 1 and parts.monitor.stopped == 1


def test_live_each_confirms_every_action(parts):
    agent, _ = make(parts, [click(), click(label="Next")], mode=Mode.LIVE)
    r = agent.run("t")
    assert len(parts.confirmer.asked) == 2
    assert len(parts.actuator.performed) == 2
    assert all(s.executed for s in r.steps[:2])


def test_live_risky_confirms_only_review(parts):
    actions = [click(), click(label="Send button")]
    agent, _ = make(parts, actions, mode=Mode.LIVE, confirm_policy=ConfirmPolicy.RISKY)
    agent.run("t")
    assert len(parts.actuator.performed) == 2
    assert len(parts.confirmer.asked) == 1
    assert parts.confirmer.asked[0][0].risk == Risk.REVIEW


def test_decline_stops(parts):
    parts.confirmer.answers = False
    agent, _ = make(parts, [click(), click()], mode=Mode.LIVE)
    r = agent.run("t")
    assert r.stop_reason == StopReason.DECLINED
    assert parts.actuator.performed == []
    assert r.steps[-1].note == "declined"


def test_kill_before_perform(parts):
    # first check at the top of the step passes, the re-check before perform fires
    parts.monitor.kill_after_calls = 1
    agent, _ = make(parts, [click()], mode=Mode.LIVE)
    r = agent.run("t")
    assert r.stop_reason == StopReason.KILLED
    assert parts.actuator.performed == []
    assert parts.monitor.stopped == 1


def test_kill_at_start(parts):
    parts.monitor.kill = True
    agent, _ = make(parts, [click()], mode=Mode.LIVE)
    assert agent.run("t").stop_reason == StopReason.KILLED
    assert parts.actuator.performed == []


def test_user_takeover(parts):
    parts.monitor.took = True
    agent, _ = make(parts, [click()], mode=Mode.LIVE)
    r = agent.run("t")
    assert r.stop_reason == StopReason.USER_TOOK_CONTROL
    assert parts.actuator.performed == []


def test_partial_then_redirect_changes_task(parts):
    events = StubEvents([
        [UserEvent(EventKind.PARTIAL, "open not")],
        [UserEvent(EventKind.REDIRECT, "actually open Mail")],
        [],
    ])
    seen = []
    agent, model = make(parts, [click(), click(), click()], events=events,
                        on_event=seen.append)
    r = agent.run("start")
    assert model.seen_tasks[:3] == ["open not", "actually open Mail", "actually open Mail"]
    assert len(seen) == 2
    assert r.task == "actually open Mail"


def test_stop_event(parts):
    events = StubEvents([[], [UserEvent(EventKind.STOP, "stop")]])
    agent, _ = make(parts, [click(), click(), click()], events=events)
    r = agent.run("t")
    assert r.stop_reason == StopReason.USER_STOPPED
    assert len(r.steps) == 1


def test_max_steps(parts):
    agent, _ = make(parts, [click()] * 10, max_steps=3)
    r = agent.run("t")
    assert r.stop_reason == StopReason.MAX_STEPS
    assert len(r.steps) == 3


def test_model_error(parts):
    agent, _ = make(parts, [], model=RaisingModel())
    r = agent.run("t")
    assert r.stop_reason == StopReason.ERROR
    assert "model is down" in r.error
    assert parts.monitor.stopped == 1


def test_blocked_never_executes(parts):
    bad = Action(ActionKind.OPEN_APP, text="rm -rf /")
    agent, _ = make(parts, [bad], mode=Mode.LIVE)
    r = agent.run("t")
    assert r.stop_reason == StopReason.BLOCKED
    assert parts.actuator.performed == [] and parts.confirmer.asked == []


def test_on_step_called(parts):
    steps = []
    agent, _ = make(parts, [click()], on_step=steps.append)
    agent.run("t")
    assert len(steps) == 2  # one click and the final done
