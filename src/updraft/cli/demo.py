"""`updraft demo`: an offline dry run with a scripted fake model. No network, no key."""

from __future__ import annotations

import pathlib
from collections import Counter

from updraft.cli.confirm import TerminalConfirmer
from updraft.types import Action, ActionKind, Mode, Risk

DEMO_TASK = "open Notes and send today's checklist to the team"
MODEL_NAME = "anthropic:claude-sonnet-5-5"    # on the sample "busy" card
CHECKLIST = "Team checklist: 1) standup at 10  2) review the draft  3) send the recap"


def demo_actions() -> list[Action]:
    from updraft.shots.stage import DEMO_BOXES, DEMO_TARGETS

    def at(name: str) -> dict:
        return {"target": DEMO_TARGETS[name], "box": DEMO_BOXES[name]}

    return [
        Action(ActionKind.CLICK, **at("new_note"), label="New Note button",
               reason="a new note gives the checklist a clean page"),
        Action(ActionKind.TYPE, **at("note_body"), text=CHECKLIST, label="the checklist",
               reason="write today's checklist into the note"),
        Action(ActionKind.CLICK, **at("send"), label="Send button",
               reason="send the checklist to the team"),
        Action(ActionKind.DONE, text="Checklist sent to the team",
               reason="the checklist is written and sent"),
    ]


def _describe(a: Action) -> str:
    if a.kind in (ActionKind.CLICK, ActionKind.DOUBLE_CLICK) and a.target:
        return "click %s at (%d, %d)" % (a.label, a.target.x, a.target.y)
    if a.kind == ActionKind.TYPE:
        return "type %r" % a.text
    if a.kind == ActionKind.DONE:
        return "done"
    return a.kind.value


def save_states(frame, plan, out_dir: pathlib.Path) -> None:
    """One frame per card state with the sample data, drawn like the live overlay."""
    from updraft.imaging import frame_from_image
    from updraft.overlay import render_marks
    from updraft.shots.stage import render_desktop

    # The confirm card is at step 3, so its screen shows the result of steps 1 and 2.
    typed = frame_from_image(render_desktop(variant="typed"))
    dry, task = Mode.DRY_RUN, DEMO_TASK
    states = {
        "main": (plan, {"mode": dry, "task": task}),
        "empty": ([], {"mode": dry}),
        "busy": (plan[:1], {"mode": dry, "task": task, "model": MODEL_NAME}),
        "error": ([], {"mode": dry, "error": "Missing ANTHROPIC_API_KEY."}),
        "confirm": (plan, {"mode": Mode.LIVE, "task": task, "done": 2}),
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    for state, (decisions, options) in states.items():
        screen = typed if state == "confirm" else frame
        render_marks(screen, decisions, state=state, sample=True,
                     **options).save(out_dir / f"{state}.png")


def run_demo(out_dir: pathlib.Path) -> int:
    from updraft.act import FakeActuator, FakeInputMonitor, FakeScreen
    from updraft.core import Agent, ScriptedModel
    from updraft.imaging import frame_from_image
    from updraft.overlay import ImageOverlay, render_marks
    from updraft.shots.stage import render_desktop

    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    frame = frame_from_image(render_desktop())

    print("Updraft demo: dry run with a scripted fake model (no network, no key)")
    print("Task: %s" % DEMO_TASK)
    print("")

    agent = Agent(
        model=ScriptedModel(demo_actions()),
        screen=FakeScreen(lambda: frame),
        actuator=FakeActuator(),
        monitor=FakeInputMonitor(),
        confirmer=TerminalConfirmer(),
        overlay=ImageOverlay(out_dir / "steps", task=DEMO_TASK, sample=True),
        mode=Mode.DRY_RUN,
    )
    result = agent.run(DEMO_TASK)

    for step in result.steps:
        # A review or blocked step shows the policy reason, not the model's reason.
        risk, reason = step.decision.risk, step.decision.reason
        if risk == Risk.SAFE:
            reason = step.action.reason or reason
        print("%d. %s — %s — %s" % (step.index, _describe(step.action), risk.value, reason))

    counts = Counter(s.decision.risk for s in result.steps)
    print("")
    print("Safety decisions")
    for risk in (Risk.SAFE, Risk.REVIEW, Risk.BLOCKED):
        print("  %s: %d" % (risk.value, counts.get(risk, 0)))
    for s in result.steps:
        if s.decision.risk == Risk.REVIEW:
            print("  Review at step %d: waits for your yes" % s.index)
    print("")

    plan = [s.decision for s in result.steps if s.action.kind != ActionKind.DONE]
    marks = render_marks(frame, plan, mode=Mode.DRY_RUN, task=DEMO_TASK, state="main",
                         sample=True)
    marks.save(out_dir / "demo.png")
    saved = out_dir / "demo.png"
    print("Saved %s" % saved)
    print("Open it: open %s (macOS) or xdg-open %s (Linux)" % (saved, saved))
    save_states(frame, plan, out_dir / "states")
    print("Saved %s" % (out_dir / "states"))
    print("Nothing was clicked: dry run.")
    return 0
