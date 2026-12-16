"""The `updraft` command: run, demo, doctor, shot."""

from __future__ import annotations

import argparse
import pathlib
import sys
from typing import Sequence

from updraft.types import ConfirmPolicy, EventKind, Mode, StopReason, is_missing_key

EXIT_DONE, EXIT_STOPPED, EXIT_ERROR = 0, 1, 2
REPEAT_MESSAGE = "Stopped: the plan repeats a step. In a dry run the screen does not change."

WARNING_BOX = [
    "+------------------------------------------------------------+",
    "| LIVE MODE: Updraft will control your mouse and keyboard.   |",
    "| It acts only after you confirm each step.                  |",
    "| To stop it at any time: press Esc twice, or move the mouse.|",
    "+------------------------------------------------------------+",
]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="updraft",
        description="A computer-use agent for any model. Dry run is the default.")
    sub = p.add_subparsers(dest="command")

    r = sub.add_parser("run", help="run a task (dry run unless --live)")
    r.add_argument("task")
    r.add_argument("--live", action="store_true", help="really click and type, after you confirm")
    r.add_argument("--model", default=None, help="model spec, such as anthropic:<id>")
    r.add_argument("--confirm", choices=["each", "risky"], default="each")
    r.add_argument("--voice", action="store_true", help="use the microphone")
    r.add_argument("--max-steps", type=int, default=20)

    d = sub.add_parser("demo", help="offline demo with a scripted fake model")
    d.add_argument("--out", default="runs")

    sub.add_parser("doctor", help="check permissions, keys and the model spec")

    s = sub.add_parser("shot", help="render an app screen with fake data")
    s.add_argument("name")
    s.add_argument("--theme", choices=["dark", "light"], default="dark")
    s.add_argument("--out", default="shots-out")
    return p


def _print_step(step) -> None:
    a = step.action
    where = " at (%d, %d)" % (a.target.x, a.target.y) if a.target else ""
    what = a.label or a.text or ""
    print("%d. %s %s%s — %s — %s%s" % (
        step.index, a.kind.value, what, where, step.decision.risk.value.upper(),
        step.decision.reason, (" [%s]" % step.note) if step.note else ""))


def _exit_code(reason: StopReason) -> int:
    if reason == StopReason.DONE:
        return EXIT_DONE
    if reason == StopReason.ERROR:
        return EXIT_ERROR
    return EXIT_STOPPED


def _print_key_help(message: str) -> None:
    """Tell the user what to do next when the error is a missing model key."""
    if is_missing_key(message):
        print("Set the key, or use a local model: --model ollama:llava", file=sys.stderr)
        print("Check setup: updraft doctor", file=sys.stderr)


def _show_final_card(overlay, result) -> None:
    """Keep the DONE, BLOCKED or error card on screen for a moment before the exit."""
    if result.stop_reason not in (StopReason.DONE, StopReason.BLOCKED, StopReason.ERROR):
        return
    try:
        if result.stop_reason == StopReason.ERROR:
            overlay.fail(result.error or "Unknown error")
        overlay.hold()
    except KeyboardInterrupt:
        pass
    except Exception as e:  # the run is over: an overlay failure must not change its result
        print("Overlay error: %s" % e, file=sys.stderr)


def _cmd_run(args) -> int:
    from updraft.cli.confirm import TerminalConfirmer
    from updraft.cli.doctor import model_spec

    try:
        from updraft.core import Agent, make_model

        policy = ConfirmPolicy(args.confirm)
        confirmer = TerminalConfirmer()
        if args.live:
            from updraft.act import make_live_backend
            from updraft.overlay import make_live_overlay
            from updraft.voice import TextEvents, make_live_voice

            # The backend first: on a machine that is not a Mac, say so before anything else.
            screen, actuator, monitor, _probe = make_live_backend()
            model = make_model(model_spec(args.model))
            print("\n".join(WARNING_BOX))
            overlay = make_live_overlay(task=args.task, confirm_policy=policy)
            overlay.waiting()
            if args.voice:
                events = make_live_voice()
            else:
                # One reader for stdin: typed lines are events, except the answer to a prompt.
                events = TextEvents()
                confirmer = TerminalConfirmer(input_fn=events.read_answer)
            mode = Mode.LIVE
        else:
            model = make_model(model_spec(args.model))
            from updraft.act import FakeActuator, FakeInputMonitor
            from updraft.overlay import ImageOverlay

            try:
                from updraft.act import make_live_backend

                screen, _a, _m, _p = make_live_backend()
            except Exception:
                from updraft.act import FakeScreen
                from updraft.imaging import frame_from_image
                from updraft.shots.stage import render_desktop

                print("No live screen here: this dry run sends a FAKE desktop image to the "
                      "model, not your screen.")
                frame = frame_from_image(render_desktop())
                screen = FakeScreen(lambda: frame)
            actuator, monitor = FakeActuator(), FakeInputMonitor()
            overlay = ImageOverlay(pathlib.Path("runs") / "steps", task=args.task)
            events = None
            mode = Mode.DRY_RUN
            print("Dry run: nothing will be clicked. Add --live to act.")

        def on_event(ev):
            # The user can change the task during a run. The card shows the new task.
            if ev.kind != EventKind.STOP and ev.text:
                overlay.task = ev.text

        def on_step(step):
            _print_step(step)
            # The screen changed: clear the old ring while the model plans the next step.
            if mode == Mode.LIVE and step.executed:
                overlay.busy()

        agent = Agent(model=model, screen=screen, actuator=actuator, monitor=monitor,
                      confirmer=confirmer, overlay=overlay, events=events,
                      mode=mode, confirm_policy=policy, max_steps=args.max_steps,
                      on_step=on_step, on_event=on_event)
        print("Task: %s" % args.task)
        if mode == Mode.LIVE:
            overlay.busy()
        result = agent.run(args.task)
    except KeyboardInterrupt:
        print("\nStopped: interrupted", file=sys.stderr)
        return EXIT_STOPPED
    except RuntimeError as e:
        print(str(e), file=sys.stderr)
        _print_key_help(str(e))
        return EXIT_ERROR
    except Exception as e:
        print("Error: %s" % e, file=sys.stderr)
        return EXIT_ERROR

    if getattr(agent, "repeated", False):
        print(REPEAT_MESSAGE)
    else:
        print("Stopped: %s" % result.stop_reason.value)
    if result.error:
        print("Error: %s" % result.error, file=sys.stderr)
        _print_key_help(result.error)
    if mode == Mode.LIVE:
        _show_final_card(overlay, result)
    return _exit_code(result.stop_reason)


def _cmd_shot(args) -> int:
    from updraft.shots.screens import SCREENS, render_screen

    if args.name not in SCREENS:
        print("Unknown shot %r. Choose one of: %s" % (args.name, ", ".join(SCREENS)),
              file=sys.stderr)
        return EXIT_ERROR
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / ("updraft-app-%s-%s.png" % (args.name, args.theme))
    render_screen(args.name, args.theme).save(path)
    print("Saved %s" % path)
    return EXIT_DONE


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(list(argv) if argv is not None else None)
    except SystemExit as e:
        return EXIT_DONE if e.code in (0, None) else EXIT_ERROR
    if args.command is None:
        parser.print_help()
        return EXIT_ERROR
    if args.command == "run":
        return _cmd_run(args)
    if args.command == "demo":
        from updraft.cli.demo import run_demo

        try:
            return run_demo(pathlib.Path(args.out))
        except Exception as e:
            print("Error: %s" % e, file=sys.stderr)
            return EXIT_ERROR
    if args.command == "doctor":
        from updraft.cli.doctor import run_doctor

        return run_doctor()
    if args.command == "shot":
        return _cmd_shot(args)
    return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
