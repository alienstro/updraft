"""The status card and the colour key, as in design/png/*.png."""

from __future__ import annotations

import functools
import pathlib
from typing import Sequence

from PIL import Image, ImageDraw, ImageFont

from updraft.overlay.layout import (CARD_BORDER, CARD_CORNERS, CARD_RADIUS, CARD_SHADOW, CARD_W,
                                    FONT_SIZE, KEY_CORNERS, TITLE_SIZE, Box, corner_box, touches)
from updraft.overlay.style import RGB, Palette
from updraft.types import Action, ActionKind, Mode, Risk, SafetyDecision, is_missing_key

FONT_DIR = pathlib.Path(__file__).parent / "fonts"
SS = 3  # supersampling factor for shapes

STATES = ("main", "empty", "busy", "error", "confirm", "done")
KEY_TEXT = {Risk.SAFE: "Safe: low risk", Risk.REVIEW: "Review: always waits for your yes",
            Risk.BLOCKED: "Blocked: never runs"}
STOP_HINT = "Esc Esc, or a mouse move, takes back control."
MAX_ROWS = 8        # more steps than this: the card shows the newest ones
MAX_TASK_LINES = 3


@functools.lru_cache(maxsize=None)
def font(size: int = FONT_SIZE, weight: int = 600):
    """Inter from the package; Pillow's default font when the file is missing."""
    try:
        return ImageFont.truetype(str(FONT_DIR / f"Inter-{weight}.ttf"), size)
    except OSError:
        return ImageFont.load_default(size=size)


def step_text(action: Action) -> str:
    """One short line for a step, such as "Click New Note"."""
    label = action.label.removesuffix(" button")
    kind = action.kind
    if kind == ActionKind.CLICK:
        return f"Click {label}".rstrip()
    if kind == ActionKind.DOUBLE_CLICK:
        return f"Double-click {label}".rstrip()
    if kind == ActionKind.TYPE:
        return f"Type {label or 'text'}"
    if kind == ActionKind.KEY:
        return "Press " + "+".join(action.keys)
    if kind == ActionKind.SCROLL:
        return "Scroll up" if action.amount < 0 else "Scroll down"
    if kind == ActionKind.OPEN_APP:
        return f"Open {action.text or label}".rstrip()
    return "Wait" if kind == ActionKind.WAIT else "Done"


def shape(base: Image.Image, box: Sequence[float], paint) -> None:
    """Paint smooth shapes inside `box`. `paint(draw, p, k)`: p maps a point, k scales a size."""
    x0, y0 = int(box[0]) - 1, int(box[1]) - 1
    w, h = int(box[2]) + 2 - x0, int(box[3]) + 2 - y0
    if x0 >= base.width or y0 >= base.height or x0 + w <= 0 or y0 + h <= 0:
        return
    big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    paint(ImageDraw.Draw(big), lambda x, y: ((x - x0) * SS, (y - y0) * SS), SS)
    patch = big.resize((w, h), Image.LANCZOS)
    base.alpha_composite(patch, dest=(max(x0, 0), max(y0, 0)), source=(max(-x0, 0), max(-y0, 0)))


def _panel(base: Image.Image, box: Box, pal: Palette, s: float) -> None:
    """A card with the ink outline and the hard offset shadow."""
    x0, y0, x1, y1 = box
    off = CARD_SHADOW * s

    def paint(d, p, k):
        r = CARD_RADIUS * s * k
        d.rounded_rectangle([p(x0 + off, y0 + off), p(x1 + off, y1 + off)], r,
                            fill=pal.shadow + (255,))
        d.rounded_rectangle([p(x0, y0), p(x1, y1)], r, fill=pal.surface + (255,),
                            outline=pal.fg + (255,), width=round(CARD_BORDER * s * k))

    shape(base, (x0, y0, x1 + off, y1 + off), paint)


def _icon(base: Image.Image, state: str, x: float, y: float, color: RGB, s: float) -> None:
    """A 28 px line icon: eye, keyboard, loader, alert or shield (on a 24 grid)."""
    u = 28 * s / 24

    def paint(d, p, k):
        c, w = color + (255,), round(2.5 * u * k)

        def at(a, b):
            return p(x + a * u, y + b * u)

        def line(*pts):
            d.line([at(*q) for q in pts], fill=c, width=w, joint="curve")

        def ring(cx, cy, r):
            d.ellipse([at(cx - r, cy - r), at(cx + r, cy + r)], outline=c, width=w)

        if state == "empty":
            d.rounded_rectangle([at(2, 4), at(22, 20)], round(2 * u * k), outline=c, width=w)
            for dot in [(6, 8), (10, 8), (14, 8), (18, 8), (8, 12), (12, 12), (16, 12)]:
                line(dot, (dot[0] + 0.3, dot[1]))
            line((7, 16), (17, 16))
        elif state == "busy":
            for a, b in [((12, 2), (12, 6)), ((12, 18), (12, 22)), ((2, 12), (6, 12)),
                         ((18, 12), (22, 12)), ((5, 5), (8, 8)), ((16, 16), (19, 19)),
                         ((5, 19), (8, 16)), ((16, 8), (19, 5))]:
                line(a, b)
        elif state == "error":
            ring(12, 12, 10)
            line((12, 8), (12, 12))
            line((12, 16), (12.3, 16))
        elif state == "confirm":
            line((12, 2.5), (19, 5), (20, 6), (20, 13), (17, 19), (12, 22), (7, 19), (4, 13),
                 (4, 6), (5, 5), (12, 2.5))
        else:
            line((2, 12), (5, 8), (8.5, 5.7), (12, 5), (15.5, 5.7), (19, 8), (22, 12),
                 (19, 16), (15.5, 18.3), (12, 19), (8.5, 18.3), (5, 16), (2, 12))
            ring(12, 12, 3)

    shape(base, (x, y, x + 28 * s, y + 28 * s), paint)


def _wrap(text: str, f, width: float, max_lines: int = 6) -> list[str]:
    lines: list[str] = []
    line = ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if f.getlength(trial) <= width:
            line = trial
            continue
        if line:
            lines.append(line)
        line = word
        while f.getlength(line) > width and len(line) > 1:   # one very long word
            cut = len(line) - 1
            while cut > 1 and f.getlength(line[:cut]) > width:
                cut -= 1
            lines.append(line[:cut])
            line = line[cut:]
    lines.append(line)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][:-1] + "…"
    return lines


def title_for(state: str, mode: Mode, number: int, error: str = "", clean: bool = True) -> str:
    """`number` is the current step. For "done", it is the count of steps that ran.

    `error` is the message of a failed run. `clean` is True when no step was tried.
    """
    if state == "error" and error:
        return "Stopped: nothing was clicked" if clean else "Stopped: an error"
    if state == "done":
        return f"Done: {number} step{'' if number == 1 else 's'} ran"
    where = "Live" if mode == Mode.LIVE else "Dry run"
    if state == "empty":
        return f"{where}: waiting"
    if state == "busy":
        return f"{where}: planning"
    if state == "error":
        return f"Stopped: step {number} is blocked"
    if state == "confirm":
        return f"{where}: step {number} waits"
    return f"Live: step {number} runs" if mode == Mode.LIVE else "Dry run: no clicks"


def hints_for(state: str, mode: Mode, number: int, error: str = "") -> list[str]:
    if state == "error" and error:
        if not is_missing_key(error):
            return [error]
        return [error, "Set the key, or use a local model:", "--model ollama:llava",
                "Check setup: updraft doctor"]
    if state == "empty":
        return ["No task yet. Say it, or type it in the terminal.",
                "updraft run: dry run, clicks nothing", "--live asks before each step",
                "--confirm risky asks only for review steps", STOP_HINT]
    if state == "busy":
        return [f"Asking the model for step {number}…", STOP_HINT]
    if state == "error":
        return ["This step never runs."]
    if state == "confirm":
        return ["Answer in the terminal:", "y run · n stop", "Esc Esc stop"]
    if mode == Mode.LIVE:
        return [STOP_HINT]
    return ["Next: add --live. Each step then waits for your yes.", STOP_HINT]


def paint_card(base: Image.Image, pal: Palette, decisions: Sequence[SafetyDecision], *,
               mode: Mode = Mode.DRY_RUN, task: str = "", state: str = "main",
               start: int = 1, done: int = 0, scale: float = 1.0, error: str = "",
               avoid: Sequence[Box] = ()) -> Box:
    """Draw the status card. Steps are numbered from `start`.

    The first `done` decisions already ran. The card takes the first corner that touches no box
    in `avoid`, or else the top right. Returns the box of the card.
    """
    if state not in STATES:
        raise ValueError(f"Unknown state {state!r}. Use one of: {', '.join(STATES)}.")
    s = scale
    text_f, small_f = font(round(FONT_SIZE * s)), font(round(FONT_SIZE * s), 500)
    title_f, num_f = font(round(TITLE_SIZE * s), 700), font(round(FONT_SIZE * s), 700)
    inner = (CARD_W - 2 * (CARD_BORDER + 20)) * s
    line_h, gap = 30 * s, 10 * s
    number = start + min(done, max(0, len(decisions) - 1))
    if state == "busy":       # the model plans the step after the known ones
        number = start + len(decisions)
    blocks = []   # (height, paint(draw, x, y))

    def text_block(lines, f, color):
        def paint(draw, x, y):
            for i, line in enumerate(lines):
                draw.text((x, y + line_h * (i + 0.5)), line, font=f, fill=color + (255,),
                          anchor="lm")

        blocks.append((line_h * len(lines), paint))

    icon_color = {"error": pal.blocked, "confirm": pal.review}.get(state, pal.accent)
    title = title_for(state, mode, done if state == "done" else number, error, not decisions)
    title_lines = _wrap(title, title_f, inner - 38 * s)

    def paint_title(draw, x, y):
        _icon(base, state, x, y + 3 * s, icon_color, s)
        for i, line in enumerate(title_lines):
            draw.text((x + 38 * s, y + 34 * s * (i + 0.5)), line, font=title_f,
                      fill=pal.fg + (255,), anchor="lm")

    blocks.append((34 * s * len(title_lines), paint_title))
    if task and state != "empty":
        text_block(_wrap(f"Task: {task}", small_f, inner, MAX_TASK_LINES), small_f, pal.muted)

    rows = []   # (number, decision, ran, lines)
    for i, d in list(enumerate(decisions))[-MAX_ROWS:]:
        ran = i < done
        label = step_text(d.action) + ("" if ran else f" · {d.risk.value}")
        rows.append((start + i, d, ran, _wrap(label, text_f, inner - 44 * s, 2)))
    heights = [max(34 * s, line_h * len(row[3])) for row in rows]

    def paint_rows(draw, x, y):
        for (n, d, ran, lines), height in zip(rows, heights):
            fill = pal.muted if ran else pal.risk_color(d.risk)
            cy = y + height / 2
            shape(base, (x, cy - 17 * s, x + 34 * s, cy + 17 * s),
                  lambda dr, p, k: dr.ellipse([p(x, cy - 17 * s), p(x + 34 * s, cy + 17 * s)],
                                              fill=fill + (255,)))
            draw.text((x + 17 * s, cy), str(n), font=num_f,
                      fill=(pal.surface if ran else pal.ink) + (255,), anchor="mm")
            status = f"· {d.risk.value}"
            for j, line in enumerate(lines):
                ty = cy + line_h * (j - (len(lines) - 1) / 2)
                tx = x + 44 * s
                # The status word is muted, the step name is not.
                head = line if ran or not line.endswith(status) else line[:-len(status)]
                draw.text((tx, ty), head, font=text_f,
                          fill=(pal.muted if ran else pal.fg) + (255,), anchor="lm")
                if head != line:
                    draw.text((tx + text_f.getlength(head), ty), status, font=text_f,
                              fill=pal.muted + (255,), anchor="lm")
            y += height + 6 * s

    if rows:
        blocks.append((sum(heights) + 6 * s * (len(rows) - 1), paint_rows))
    current = decisions[done] if state in ("main", "confirm") and done < len(decisions) else None
    if current is not None and current.risk == Risk.REVIEW:
        text_block(_wrap(current.reason, small_f, inner, 2), small_f, pal.muted)
    for hint in hints_for(state, mode, number, error):
        text_block(_wrap(hint, small_f, inner), small_f, pal.muted)

    pad_y = (CARD_BORDER + 16) * s
    height = sum(h for h, _ in blocks) + gap * (len(blocks) - 1) + 2 * pad_y
    size = (round(CARD_W * s), round(height))
    boxes = [corner_box(c, size, base.size, s) for c in CARD_CORNERS]
    box = next((b for b in boxes if not touches(b, avoid, s)), boxes[0])
    x0, y0 = box[:2]
    _panel(base, box, pal, s)
    draw = ImageDraw.Draw(base)
    x, y = x0 + (CARD_BORDER + 20) * s, y0 + pad_y
    for h, paint in blocks:
        paint(draw, x, y)
        y += h + gap
    return box


def key_box(frame_size: tuple[int, int], scale: float = 1.0,
            corner: str = KEY_CORNERS[0]) -> Box:
    """Box of the colour key card at a corner, by default the bottom left."""
    s = scale
    f = font(round(FONT_SIZE * s), 700)
    widest = max(f.getlength(t) for t in KEY_TEXT.values())
    width = round(2 * (CARD_BORDER + 18) * s + 32 * s + widest)
    height = round((2 * (CARD_BORDER + 14) + 3 * 26 + 2 * 10) * s)
    return corner_box(corner, (width, height), frame_size, s)


def paint_key(base: Image.Image, pal: Palette, scale: float = 1.0, *,
              avoid: Sequence[Box] = (), card: Box | None = None) -> Box:
    """Draw the colour key in the first corner clear of the `card` and of the `avoid` boxes."""
    s = scale
    boxes = [key_box(base.size, s, c) for c in KEY_CORNERS]
    off_card = [b for b in boxes if card is None or not touches(b, [card], s)] or boxes
    box = next((b for b in off_card if not touches(b, avoid, s)), off_card[0])
    _panel(base, box, pal, s)
    f = font(round(FONT_SIZE * s), 700)
    x = box[0] + (CARD_BORDER + 18) * s
    for k, (risk, text) in enumerate(KEY_TEXT.items()):
        cy = box[1] + (CARD_BORDER + 14 + 13 + 36 * k) * s
        color = pal.risk_color(risk) + (255,)
        shape(base, (x, cy - 10 * s, x + 20 * s, cy + 10 * s),
              lambda d, p, n: d.ellipse([p(x, cy - 10 * s), p(x + 20 * s, cy + 10 * s)],
                                        outline=color, width=round(5 * s * n)))
        ImageDraw.Draw(base).text((x + 32 * s, cy), text, font=f, fill=pal.fg + (255,),
                                  anchor="lm")
    return box
