"""Ask the user in the terminal before a step runs. The default answer is No."""

from __future__ import annotations

import sys
from typing import Callable, TextIO

from updraft.types import Action, SafetyDecision


def describe_action(a: Action) -> str:
    k = a.kind.value
    where = " at (%d, %d)" % (a.target.x, a.target.y) if a.target else ""
    what = " " + a.label if a.label else ""
    if a.text and k in ("type", "open_app"):
        what = " " + repr(a.text)
    if a.keys:
        what = " " + "+".join(a.keys)
    return k + what + where


class TerminalConfirmer:
    def __init__(self, input_fn: Callable[[str], str] = input, output: TextIO | None = None):
        self.input_fn = input_fn
        self.output = output if output is not None else sys.stdout

    def confirm(self, decision: SafetyDecision, step_index: int) -> bool:
        out = self.output
        print("Step %d: %s" % (step_index, describe_action(decision.action)), file=out)
        print("  Risk: %s" % decision.risk.value.upper(), file=out)
        print("  Reason: %s" % decision.reason, file=out)
        try:
            answer = self.input_fn("Run this step? [y/N] ")
        except (EOFError, KeyboardInterrupt):
            print("", file=out)
            return False
        return answer.strip().lower() in ("y", "yes")
