"""`updraft demo`: an offline dry run with a scripted fake model. No network, no key."""

from __future__ import annotations

import pathlib
from collections import Counter

from updraft.cli.confirm import TerminalConfirmer
from updraft.types import Action, ActionKind, Mode, Point, Risk

DEMO_TASK = "open Notes and send today's checklist to the team"
CHECKLIST = "Team checklist: 1) standup at 10  2) review the draft  3) send the recap"


def demo_actions() -> list[Action]:
    from updraft.shots.stage import DEMO_TARGETS

    def pt(name: str) -> Point:
        return DEMO_TARGETS[name]

    return [
        Action(ActionKind.CLICK, target=pt("dock_notes"), label="Notes icon",
               reason="Notes is in the dock, so I open it first"),
        Action(ActionKind.CLICK, target=pt("new_note"), label="New Note button",
               reason="a new note gives the checklist a clean page"),
        Action(ActionKind.TYPE, target=pt("note_body"), text=CHECKLIST, label="note body",
               reason="write today's checklist into the note"),
        Action(ActionKind.CLICK, target=pt("send"), label="Send button",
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
        overlay=ImageOverlay(out_dir / "steps"),
        mode=Mode.DRY_RUN,
    )
    result = agent.run(DEMO_TASK)

    for step in result.steps:
        print("%d. %s — %s — %s" % (
            step.index, _describe(step.action), step.decision.risk.value.upper(),
            step.action.reason or step.decision.reason))

    counts = Counter(s.decision.risk for s in result.steps)
    print("")
    print("Safety decisions")
    for risk in (Risk.SAFE, Risk.REVIEW, Risk.BLOCKED):
        print("  %s: %d" % (risk.value.upper(), counts.get(risk, 0)))
    for s in result.steps:
        if s.decision.risk == Risk.REVIEW:
            print("  Would pause for you at step %d: %s (%s)" % (
                s.index, _describe(s.action), s.decision.reason))
    print("")

    clicks = [s.decision for s in result.steps if s.action.target is not None]
    marks = render_marks(frame, clicks)
    marks.save(out_dir / "demo.png")
    print("Saved %s" % (out_dir / "demo.png"))
    print("Nothing was clicked: dry run.")
    return 0
