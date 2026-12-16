"""The system prompt and the parser for the model's one-action reply."""

from __future__ import annotations

import json
import re
from typing import Sequence

from updraft.types import Action, ActionKind, Point, Step

SYSTEM_PROMPT = """You control a Mac for the user, one step at a time.
You get the task, a screenshot and the steps taken so far. Reply with exactly one JSON
object and nothing else:
{"kind": "click|double_click|type|key|scroll|open_app|wait|done", "x": 0, "y": 0,
 "text": "", "keys": [], "amount": 0, "label": "", "reason": ""}
- x and y are pixels in the screenshot, origin top-left (for click, double_click, scroll).
- type: put the text to type in "text". key: put the combo in "keys", such as ["cmd", "n"].
- scroll: "amount" is lines, negative is up. wait: "amount" is milliseconds.
- open_app: put the app name in "text". done: put a short summary in "text".
- "label" says what is at the target, such as "Send button". "reason" is one short line.
Reply with done when the task is complete. Never add prose outside the JSON object."""

DRY_RUN_NOTE = ("This is a dry run. Nothing is clicked or typed. "
                "The screen does not change between steps. Plan the next step as if the "
                "earlier steps worked. Reply with done when the plan is complete.")

_FENCE = re.compile(r"```(?:json)?\s*(\{.*\})\s*```", re.DOTALL)


def parse_action(text: str) -> Action:
    """Parse a fenced or bare JSON object into an Action. Raises ValueError otherwise."""
    if not isinstance(text, str):
        raise ValueError("model reply is not text")
    s = text.strip()
    m = _FENCE.fullmatch(s)
    if m:
        s = m.group(1)
    try:
        data = json.loads(s)
    except json.JSONDecodeError as e:
        raise ValueError(f"model reply is not a JSON object: {e}") from None
    if not isinstance(data, dict):
        raise ValueError("model reply is not a JSON object")
    try:
        kind = ActionKind(str(data.get("kind", "")).lower())
    except ValueError:
        raise ValueError(f"unknown action kind: {data.get('kind')!r}") from None
    target = None
    if data.get("x") is not None and data.get("y") is not None:
        try:
            target = Point(int(data["x"]), int(data["y"]))
        except (TypeError, ValueError):
            raise ValueError("x and y must be numbers") from None
    keys = data.get("keys") or []
    if not isinstance(keys, list) or not all(isinstance(k, str) for k in keys):
        raise ValueError("keys must be a list of strings")
    try:
        amount = int(data.get("amount") or 0)
    except (TypeError, ValueError):
        raise ValueError("amount must be a number") from None
    text_v = data.get("text")
    return Action(
        kind=kind,
        target=target,
        text=None if text_v is None else str(text_v),
        keys=tuple(keys),
        amount=amount,
        label=str(data.get("label") or ""),
        reason=str(data.get("reason") or ""),
    )


def describe_action(a: Action) -> str:
    parts = [a.kind.value]
    if a.target:
        parts.append(f"at ({a.target.x},{a.target.y})")
    if a.text:
        parts.append(f"text={a.text!r}")
    if a.keys:
        parts.append("keys=" + "+".join(a.keys))
    if a.amount:
        parts.append(f"amount={a.amount}")
    if a.label:
        parts.append(f"label={a.label!r}")
    return " ".join(parts)


def history_text(history: Sequence[Step], limit: int = 6) -> str:
    if not history:
        return "No steps yet."
    lines = [f"{s.index}. {describe_action(s.action)} ({s.note or 'planned'})"
             for s in list(history)[-limit:]]
    return "Steps so far:\n" + "\n".join(lines)


def user_text(task: str, history: Sequence[Step], dry_run: bool = False) -> str:
    note = f"{DRY_RUN_NOTE}\n" if dry_run else ""
    return f"Task: {task}\n{history_text(history)}\n{note}Reply with the next action as JSON."
