"""The status card, the colour key and the sample pill, as in design/png/*.png."""

from __future__ import annotations

import functools
import math
import pathlib
import re
from typing import Sequence

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from updraft.overlay.layout import (CARD_BORDER, CARD_CORNERS, CARD_RADIUS, CARD_W, FONT_SIZE,
                                    KEY_CORNERS, TEXT_SIZE, TITLE_SIZE, Box, corner_box, touches)
from updraft.overlay.style import RGB, Palette
from updraft.types import Action, ActionKind, Mode, Risk, SafetyDecision, is_missing_key

FONT_DIR = pathlib.Path(__file__).parent / "fonts"
SS = 3  # supersampling factor for shapes

STATES = ("main", "empty", "busy", "error", "confirm", "done")
KEY_TEXT = {Risk.SAFE: "Safe: low risk", Risk.REVIEW: "Review: always waits for your yes",
            Risk.BLOCKED: "Blocked: never runs"}
SAMPLE_TEXT = "Sample desktop · fake data"
MOUSE_TEXT = "A mouse move also takes back control."
EMPTY_MODES = ["`updraft run` plans and clicks nothing", "`--live` asks before each step",
               "`--live --confirm risky` pauses only on review steps"]
MAX_ROWS = 8        # more steps than this: the card shows the newest ones
MAX_TASK_LINES = 3
MAX_ERROR_LINES = 6  # a long provider error must not push the card off the screen

# Sizes of design/screens/app-screen.css, in design pixels.
PAD_X, PAD_TOP, PAD_BOTTOM, GAP = 24, 20, 18, 14
LINE_H = TEXT_SIZE * 1.4
KBD_H = 33


@functools.lru_cache(maxsize=None)
def font(size: int = FONT_SIZE, weight: int = 600, family: str = "ui"):
    """A font from the package: "ui", "serif" (titles) or "mono" (code).

    Pillow's default font when the file is missing.
    """
    name = {"serif": "SourceSerif4-Semibold", "mono": "JetBrainsMono-Medium"}.get(
        family, f"HankenGrotesk-{weight}")
    try:
        return ImageFont.truetype(str(FONT_DIR / f"{name}.ttf"), size)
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


def _box(base: Image.Image, box: Sequence[float], radius: float, fill: RGB,
         line: RGB | None = None, width: float = 1, bottom: float | None = None) -> None:
    """A rounded box with an optional border. `bottom` makes the bottom border thicker."""
    x0, y0, x1, y1 = box
    r = min(radius, (x1 - x0) / 2, (y1 - y0) / 2)

    def paint(d, p, k):
        solid = fill + (255,)
        if line is None:
            d.rounded_rectangle([p(x0, y0), p(x1, y1)], r * k, fill=solid)
            return
        d.rounded_rectangle([p(x0, y0), p(x1, y1)], r * k, fill=line + (255,))
        d.rounded_rectangle([p(x0 + width, y0 + width), p(x1 - width, y1 - (bottom or width))],
                            max(0, r - width) * k, fill=solid)

    shape(base, box, paint)


def _panel(base: Image.Image, box: Box, pal: Palette, s: float,
           radius: float = CARD_RADIUS) -> None:
    """A card: surface fill, 1 px border and a soft shadow."""
    x0, y0, x1, y1 = box
    r = min(radius * s, (y1 - y0) / 2)
    for dy, blur, color in pal.shadows:
        sigma = blur * s / 2
        m = math.ceil(2 * sigma + dy * s) + 2
        patch = Image.new("RGBA", (x1 - x0 + 2 * m, y1 - y0 + 2 * m), color[:3] + (0,))
        mask = Image.new("L", patch.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            [m, m + dy * s, m + x1 - x0, m + dy * s + y1 - y0], r, fill=color[3])
        patch.putalpha(mask.filter(ImageFilter.GaussianBlur(sigma)))
        base.alpha_composite(patch, dest=(max(x0 - m, 0), max(y0 - m, 0)),
                             source=(max(m - x0, 0), max(m - y0, 0)))
    _box(base, box, r, pal.surface, pal.line, max(1.0, CARD_BORDER * s))


def _arc(cx: float, cy: float, r: float, a0: float, a1: float) -> list[tuple[float, float]]:
    steps = max(4, int(abs(a1 - a0) / 10))
    angles = (math.radians(a0 + (a1 - a0) * i / steps) for i in range(steps + 1))
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in angles]


def _curve(p0, p1, p2, p3, steps: int = 12) -> list[tuple[float, float]]:
    def at(t, i):
        u = 1 - t
        return u ** 3 * p0[i] + 3 * u * u * t * p1[i] + 3 * u * t * t * p2[i] + t ** 3 * p3[i]

    return [(at(n / steps, 0), at(n / steps, 1)) for n in range(steps + 1)]


# The Lucide icons of tools/design_screens.py, as polylines on a 24 grid.
ICONS = {
    "check": [[(20, 6), (9, 17), (4, 12)]],
    "wind": [_arc(14, 18, 2, 126.87, -90) + [(2, 16)],
             _arc(19.5, 9.5, 2.5, 216.87, 450) + [(2, 12)],
             _arc(11, 6, 2, 233.13, 450) + [(2, 8)]],
    "eye": [_curve((2, 12), (2, 12), (5, 5), (12, 5)) + _curve((12, 5), (19, 5), (22, 12), (22, 12))
            + _curve((22, 12), (22, 12), (19, 19), (12, 19))
            + _curve((12, 19), (5, 19), (2, 12), (2, 12)), _arc(12, 12, 3, 0, 360)],
    "alert": [_arc(12, 12, 10, 0, 360), [(12, 8), (12, 12)], [(12, 16), (12.01, 16)]],
    "shield": [_curve((20, 13), (20, 18), (16.5, 20.5), (12.34, 21.95))
               + _curve((11.67, 21.94), (7.5, 20.5), (4, 18), (4, 13))
               + _arc(5, 6, 1, 180, 270) + _curve((5, 5), (7, 5), (9.5, 3.8), (11.24, 2.28))
               + [(12, 2)] + _curve((12.76, 2.28), (14.51, 3.81), (17, 5), (19, 5))
               + _arc(19, 6, 1, 270, 360) + [(20, 13)]],
}


def _icon(base: Image.Image, name: str, x: float, y: float, size: float, color: RGB,
          stroke: float = 2.0) -> None:
    """A line icon of `size` with its top-left corner at (x, y)."""
    u = size / 24

    def paint(d, p, k):
        c, w = color + (255,), stroke * u * k
        for points in ICONS[name]:
            q = [p(x + a * u, y + b * u) for a, b in points]
            d.line(q, fill=c, width=max(1, round(w)), joint="curve")
            for cx, cy in (q[0], q[-1]):           # round caps
                d.ellipse([cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2], fill=c)

    shape(base, (x - u, y - u, x + size + u, y + size + u), paint)


def _text(base: Image.Image, xy, text: str, f, color: RGB, anchor: str = "lm") -> None:
    ImageDraw.Draw(base).text(xy, text, font=f, fill=color + (255,), anchor=anchor)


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


def _rich(text: str, f, code_f, width: float) -> list[list[tuple[float, str, bool]]]:
    """Lines of (x, text, is_code) runs. `backticks` mark code, which never breaks at a space."""
    lines = []
    space = f.getlength(" ")
    for paragraph in text.split("\n"):
        line: list[tuple[float, str, bool]] = []
        end = 0.0
        for i, part in enumerate(paragraph.split("`")):
            code = i % 2 == 1
            face = code_f if code else f
            for word in ([part] if code else part.split()):
                if line and end + space + face.getlength(word) > width:
                    lines.append(line)
                    line = []
                *cut, word = _wrap(word, face, width)     # a word that is wider than the card
                lines.extend([(0.0, piece, code)] for piece in cut)
                if line and not code and not line[-1][2]:     # join the plain words to one run
                    x, before, _ = line[-1]
                    line[-1] = (x, f"{before} {word}", False)
                    end = x + f.getlength(line[-1][1])
                else:
                    x = end + space if line else 0.0
                    line.append((x, word, code))
                    end = x + face.getlength(word)
        lines.append(line)
    return lines


def title_for(state: str, mode: Mode, number: int, error: str = "", clean: bool = True) -> str:
    """`number` is the current step. It is a step count for "done" and for a dry "main".

    `error` is the message of a failed run. `clean` is True when no step was tried.
    """
    steps = f"{number} step{'' if number == 1 else 's'}"
    if state == "error" and error:
        return "Nothing was clicked" if clean else "Stopped: an error"
    if state == "done":
        return f"Done: {steps} ran"
    if state == "empty":
        return "Waiting for a task"
    if state == "busy":
        return f"Planning step {number}"
    if state == "error":
        return f"Stopped: step {number} is blocked"
    if state == "confirm":
        return f"Step {number} waits for your yes"
    return f"Step {number} runs" if mode == Mode.LIVE else f"Plan ready: {steps}"


def body_for(state: str, mode: Mode, error: str = "", model: str = "") -> list[str]:
    """The paragraphs under the step list. `backticks` mark code."""
    if state == "error" and error:
        if not is_missing_key(error):
            return [" ".join(error.split()).replace("`", "'")]
        key = re.search(r"\w+_API_KEY", error)
        return [f"The model key is missing: `{key.group()}`" if key else error,
                "Set the key, or use a local model\n`--model ollama:llava`"]
    if state == "error":
        return ["This step never runs."]
    if state == "empty":
        return ["Say the task, or type it in the terminal."]
    if state == "busy":
        return [f"Asking the model\n`{model}`" if model else "Asking the model"]
    if state == "main" and mode == Mode.DRY_RUN:
        return ["Nothing was clicked. Add `--live` to run it; each step then waits for your yes."]
    return []


def footer_for(state: str, error: str = "") -> list:
    """The rows under the divider: a text, or a list of (keycaps, label) pairs."""
    esc = (("Esc", "Esc"), "Take back control")
    if state == "error" and error:
        return ["Check the setup with `updraft doctor`"] if is_missing_key(error) else []
    if state == "confirm":
        # Cmd Tab keeps the mouse still, so the takeover does not stop the run.
        return ["Answer in the terminal",
                [(("Cmd", "Tab"), "Go to the terminal"), (("y", "Return"), "Run this step"),
                 (("n", "Return"), "Stop the run"), esc]]
    return [[esc], MOUSE_TEXT]


def _chip(state: str, mode: Mode, pal: Palette) -> tuple[str, str, RGB]:
    """(icon, word, color) of the mode chip."""
    if state == "error":
        return "alert", "Stopped", pal.muted
    if mode == Mode.DRY_RUN:
        return "eye", "Dry run", pal.muted
    # The chip stays neutral: the status colours mark only rings and steps.
    return "shield", "Live", pal.muted


def paint_card(base: Image.Image, pal: Palette, decisions: Sequence[SafetyDecision], *,
               mode: Mode = Mode.DRY_RUN, task: str = "", state: str = "main",
               start: int = 1, done: int = 0, scale: float = 1.0, error: str = "",
               model: str = "", avoid: Sequence[Box] = (), planning: bool = False) -> Box:
    """Draw the status card. Steps are numbered from `start`.

    The first `done` decisions already ran. The card takes the first corner that touches no box
    in `avoid`, or else the top right. `model` is the name on the "busy" card. Returns the box
    of the card. `planning` is True while a dry run can still add steps.
    """
    if state not in STATES:
        raise ValueError(f"Unknown state {state!r}. Use one of: {', '.join(STATES)}.")
    s = scale
    text_f = font(round(TEXT_SIZE * s), 400)
    step_f = font(round(TEXT_SIZE * s), 500)
    small_f = font(round(FONT_SIZE * s), 500)
    strong_f = font(round(FONT_SIZE * s), 600)
    title_f = font(round(TITLE_SIZE * s), family="serif")
    code_f = font(round(FONT_SIZE * s), family="mono")
    inner = (CARD_W - 2 * (CARD_BORDER + PAD_X)) * s
    line_h = LINE_H * s

    number = start + min(done, max(0, len(decisions) - 1))
    if state == "busy":       # the model plans the step after the known ones
        number = start + len(decisions)
    elif state == "done":
        number = done
    elif state == "main" and mode == Mode.DRY_RUN:
        number = len(decisions)
    current = decisions[done] if state in ("main", "confirm") and done < len(decisions) else None
    waits_review = current is not None and current.risk == Risk.REVIEW
    marks_now = state in ("confirm", "error") or (state == "main" and mode == Mode.LIVE)
    blocks = []   # (height, paint(x, y))

    def paragraph(text: str, color: RGB, max_lines: int | None = None):
        lines = _rich(text, text_f, code_f, inner)
        if max_lines and len(lines) > max_lines:
            lines = lines[:max_lines]
            x, last, code = lines[-1][-1]
            lines[-1][-1] = (x, last[:-1] + "…", code)

        ascent, descent = text_f.getmetrics()

        def paint(x, y):
            for i, line in enumerate(lines):
                base_y = y + line_h * (i + 0.5) + (ascent - descent) / 2   # one baseline
                for dx, run, code in line:
                    _text(base, (x + dx, base_y), run, code_f if code else text_f,
                          pal.fg if code else color, "ls")

        return (line_h * len(lines), paint)

    def stack(parts, gap: float):
        def paint(x, y):
            for h, part in parts:
                part(x, y)
                y += h + gap

        return (sum(h for h, _ in parts) + gap * (len(parts) - 1), paint)

    def paint_header(x, y):
        cy = y + 16 * s
        _icon(base, "wind", x, cy - 10 * s, 20 * s, pal.accent)
        _text(base, (x + 28 * s, cy), "Updraft", strong_f, pal.fg)
        icon, word, color = _chip(state, mode, pal)
        left = x + inner - 42 * s - small_f.getlength(word)
        _box(base, (left, y, x + inner, y + 32 * s), 16 * s, pal.surface2)
        _icon(base, icon, left + 8 * s, cy - 9 * s, 18 * s, color)
        _text(base, (left + 32 * s, cy), word, small_f, color)

    blocks.append((32 * s, paint_header))

    heading = "busy" if planning and state == "main" and mode == Mode.DRY_RUN else state
    title_lines = _wrap(title_for(heading, mode, number, error, not decisions), title_f, inner)
    title_h = TITLE_SIZE * 1.2 * s

    def paint_title(x, y):
        for i, line in enumerate(title_lines):
            _text(base, (x, y + title_h * (i + 0.5)), line, title_f, pal.fg)

    blocks.append((title_h * len(title_lines), paint_title))
    task = " ".join(task.split())     # a line break in the task must not break the wrap
    if task and state != "empty":
        blocks.append(paragraph(f"Task: {task}".replace("`", "'"), pal.muted, MAX_TASK_LINES))

    rows = []   # (number, decision, kind, lines, height)
    for i, d in list(enumerate(decisions))[-MAX_ROWS:]:
        ran = i < done and mode == Mode.LIVE     # in a dry run, nothing ran
        kind = "done" if ran else "now" if i == done and marks_now else "next"
        tag_w = 0 if kind == "done" else small_f.getlength(d.risk.value) + 12 * s
        lines = _wrap(step_text(d.action), step_f, inner - 42 * s - tag_w, 2)
        rows.append((start + i, d, kind, lines, max(30 * s, line_h * len(lines))))

    def paint_rows(x, y):
        for n, d, kind, lines, height in rows:
            cy = y + height / 2
            disc = (x, cy - 15 * s, x + 30 * s, cy + 15 * s)
            if kind == "done":
                _box(base, disc, 15 * s, pal.surface2)
                _icon(base, "check", x + 6 * s, cy - 9 * s, 18 * s, pal.muted, 2.5)
            else:
                now = kind == "now"
                _box(base, disc, 15 * s, pal.risk_color(d.risk) if now else pal.surface,
                     None if now else pal.line, max(1.0, s))
                _text(base, (x + 15 * s, cy), str(n), strong_f, pal.ink if now else pal.muted,
                      "mm")
            for j, line in enumerate(lines):
                ty = cy + line_h * (j - (len(lines) - 1) / 2)
                _text(base, (x + 42 * s, ty), line, step_f,
                      pal.muted if kind == "done" else pal.fg)
            if kind != "done":    # the status word, after the last line
                _text(base, (x + 54 * s + step_f.getlength(lines[-1]), ty), d.risk.value,
                      small_f, pal.risk_text(d.risk))
            y += height + 8 * s

    if rows:
        blocks.append((sum(r[4] for r in rows) + 8 * s * (len(rows) - 1), paint_rows))
    if waits_review:
        reason = " ".join(current.reason.split()).replace("`", "'")
        blocks.append(paragraph(reason, pal.fg, 2))
    # An error message or a blocked step is the reason of the stop, so it reads as main text.
    for i, text in enumerate(body_for(state, mode, error, model)):
        cap = MAX_ERROR_LINES if state == "error" and error else None
        blocks.append(paragraph(text, pal.fg if state == "error" and i == 0 else pal.muted, cap))
    if state == "empty":
        blocks.append(stack([paragraph(t, pal.muted) for t in EMPTY_MODES], 6 * s))

    def keys(pairs):
        placed, x, row = [], 0.0, 0     # (x, row, keycaps with widths, label)
        for caps, label in pairs:
            caps = [(c, max(30 * s, strong_f.getlength(c) + 18 * s)) for c in caps]
            width = sum(w + 6 * s for _, w in caps) + text_f.getlength(label)
            if x and x + width > inner:
                x, row = 0.0, row + 1
            placed.append((x, row, caps, label))
            x += width + 16 * s

        def paint(x0, y0):
            for dx, n, caps, label in placed:
                x, top = x0 + dx, y0 + n * (KBD_H + 8) * s
                for cap, w in caps:
                    _box(base, (x, top, x + w, top + KBD_H * s), 7 * s, pal.surface2, pal.line,
                         max(1.0, s), max(2.0, 2 * s))
                    _text(base, (x + w / 2, top + 16 * s), cap, strong_f, pal.fg, "mm")
                    x += w + 6 * s
                _text(base, (x, top + KBD_H * s / 2), label, text_f, pal.fg)

        return (((row + 1) * KBD_H + row * 8) * s, paint)

    footer = [paragraph(item, pal.muted) if isinstance(item, str) else keys(item)
              for item in footer_for(state, error)]
    if footer:
        height, paint_footer = stack(footer, 10 * s)
        rule = max(1, round(s))

        def paint_divided(x, y):
            ImageDraw.Draw(base).rectangle([x, y, x + inner - 1, y + rule - 1],
                                           fill=pal.line + (255,))
            paint_footer(x, y + rule + 14 * s)

        blocks.append((rule + 14 * s + height, paint_divided))

    edge = CARD_BORDER * s
    height = (sum(h for h, _ in blocks) + GAP * s * (len(blocks) - 1)
              + (PAD_TOP + PAD_BOTTOM) * s + 2 * edge)
    size = (round(CARD_W * s), round(height))
    boxes = [corner_box(c, size, base.size, s) for c in CARD_CORNERS]
    box = next((b for b in boxes if not touches(b, avoid, s)), boxes[0])
    _panel(base, box, pal, s)
    x, y = box[0] + edge + PAD_X * s, box[1] + edge + PAD_TOP * s
    for h, paint in blocks:
        paint(x, y)
        y += h + GAP * s
    return box


def key_box(frame_size: tuple[int, int], scale: float = 1.0,
            corner: str = KEY_CORNERS[0]) -> Box:
    """Box of the colour key card at a corner, by default the bottom left."""
    s = scale
    f = font(round(FONT_SIZE * s), 500)
    widest = max(f.getlength(t) for t in KEY_TEXT.values())
    width = round((2 * (CARD_BORDER + 18) + 18 + 12) * s + widest)
    height = round((2 * (CARD_BORDER + 14) + 3 * 24 + 2 * 10) * s)
    return corner_box(corner, (width, height), frame_size, s)


def paint_key(base: Image.Image, pal: Palette, scale: float = 1.0, *,
              avoid: Sequence[Box] = (), card: Box | None = None) -> Box:
    """Draw the colour key in the first corner clear of the `card` and of the `avoid` boxes."""
    s = scale
    boxes = [key_box(base.size, s, c) for c in KEY_CORNERS]
    off_card = [b for b in boxes if card is None or not touches(b, [card], s)] or boxes
    box = next((b for b in off_card if not touches(b, avoid, s)), off_card[0])
    _panel(base, box, pal, s)
    f = font(round(FONT_SIZE * s), 500)
    x = box[0] + (CARD_BORDER + 18) * s
    for k, (risk, text) in enumerate(KEY_TEXT.items()):
        cy = box[1] + (CARD_BORDER + 14 + 12 + 34 * k) * s
        _box(base, (x, cy - 9 * s, x + 18 * s, cy + 9 * s), 6 * s, pal.surface,
             pal.risk_color(risk), 3 * s)
        _text(base, (x + 30 * s, cy), text, f, pal.fg)
    return box


def paint_sample(base: Image.Image, pal: Palette, scale: float = 1.0) -> Box:
    """The pill that marks a frame with fake data, at the top left. Live runs never draw it."""
    s = scale
    f = font(round(FONT_SIZE * s), 500)
    x, y = round(40 * s), round(44 * s)
    pad = (CARD_BORDER + 14) * s
    box = (x, y, x + round(2 * pad + f.getlength(SAMPLE_TEXT)), y + round(38 * s))
    _panel(base, box, pal, s, radius=999)
    _text(base, (x + pad, (box[1] + box[3]) / 2), SAMPLE_TEXT, f, pal.muted)
    return box
