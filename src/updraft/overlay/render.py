"""Draw the overlay: a ring and a number per action, the status card and the colour key."""

from __future__ import annotations

from typing import Sequence

from PIL import Image, ImageDraw

from updraft.imaging import image_from_frame
from updraft.overlay.card import font, paint_card, paint_key, paint_sample, shape
from updraft.overlay.layout import (BADGE_RADIUS, BADGE_STROKE, BOX_PAD, BOX_RADIUS, FONT_SIZE,
                                    HALO_WIDTH, RING_MARGIN, RING_RADIUS, RING_WIDTH, Box,
                                    touches)
from updraft.overlay.style import RGB, RGBA, Palette, palette_for
from updraft.types import Action, Frame, Mode, SafetyDecision


def ring_rect(action: Action, scale: float = 1.0):
    """(box, corner radius, badge centre) of the ring of an action, or None without a mark."""
    s = scale
    if action.box is not None:
        x, y, w, h = action.box
        pad = BOX_PAD * s
        box = (x - pad, y - pad, x + w + pad, y + h + pad)
        return box, BOX_RADIUS * s, (box[0], box[1])
    if action.target is None:
        return None
    cx, cy, r = action.target.x, action.target.y, RING_RADIUS * s
    corner = r * 0.7071      # the top-left point of the circle
    return (cx - r, cy - r, cx + r, cy + r), r, (cx - corner, cy - corner)


def _keep_clear(action: Action, s: float) -> Box | None:
    """The area of the ring and its badge, with the margin, or None without a mark."""
    found = ring_rect(action, s)
    if found is None:
        return None
    (x0, y0, x1, y1), _, (bx, by) = found
    br, m = BADGE_RADIUS * s, RING_MARGIN * s
    return (min(x0, bx - br) - m, min(y0, by - br) - m,
            max(x1, bx + br) + m, max(y1, by + br) + m)


def _stroke(base: Image.Image, box, radius: float, width: float, color: RGB | RGBA) -> None:
    """A rounded outline of `width`, centred on the edge of `box`."""
    half = width / 2
    x0, y0, x1, y1 = box[0] - half, box[1] - half, box[2] + half, box[3] + half

    # Pillow strokes inward, so the outer edge is half a width outside the box.
    shape(base, (x0, y0, x1, y1), lambda d, p, k: d.rounded_rectangle(
        [p(x0, y0), p(x1, y1)], (radius + half) * k, outline=color if len(color) == 4 else color + (255,),
        width=round(width * k)))


def _paint_mark(base: Image.Image, action: Action, number: int, color: RGB, pal: Palette,
                s: float) -> None:
    found = ring_rect(action, s)
    if found is None:
        return
    box, radius, (bx, by) = found
    _stroke(base, box, radius, HALO_WIDTH * s, pal.halo)
    _stroke(base, box, radius, RING_WIDTH * s, color)

    br = BADGE_RADIUS * s
    disc = (bx - br, by - br, bx + br, by + br)
    shape(base, disc, lambda d, p, k: d.ellipse(
        [p(disc[0], disc[1]), p(disc[2], disc[3])], fill=color + (255,)))
    _stroke(base, disc, br, BADGE_STROKE * s, pal.halo)    # on top, so that it blends
    if -br < bx < base.width + br and -br < by < base.height + br:
        ImageDraw.Draw(base).text((bx, by), str(number), font=font(round(FONT_SIZE * s), 700),
                                  fill=pal.ink + (255,), anchor="mm")


def draw_overlay(base: Image.Image, decisions: Sequence[SafetyDecision], theme: str = "dark", *,
                 mode: Mode = Mode.DRY_RUN, task: str = "", state: str = "main",
                 start: int = 1, done: int = 0, scale: float = 1.0, error: str = "",
                 model: str = "", sample: bool = False, planning: bool = False) -> None:
    """Draw on an RGBA image. Steps are numbered from `start`.

    The first `done` steps already ran. They get no ring, because the screen changes after a
    step. The card list keeps them. `sample` marks a frame with fake data. `planning` marks a
    dry run that can still add steps.
    """
    pal = palette_for(theme)
    pending = list(enumerate(decisions))[done:]
    rings = [box for _, d in pending if (box := _keep_clear(d.action, scale)) is not None]

    def paint_marks() -> None:
        for i, d in pending:
            _paint_mark(base, d.action, start + i, pal.risk_color(d.risk), pal, scale)

    if sample:
        paint_sample(base, pal, scale)
    paint_marks()
    card = paint_card(base, pal, decisions, mode=mode, task=task, state=state, start=start,
                      done=done, scale=scale, error=error,
                      model=model, avoid=rings, planning=planning)
    key = paint_key(base, pal, scale, avoid=rings, card=card)
    if touches(card, rings, scale) or touches(key, rings, scale):    # no corner was free
        paint_marks()


def render_marks(frame: Frame, decisions: Sequence[SafetyDecision], theme: str = "dark",
                 **options) -> Image.Image:
    """Return a new RGB image: the frame with the overlay. `options` as in draw_overlay."""
    base = image_from_frame(frame).convert("RGBA")
    draw_overlay(base, decisions, theme, **options)
    return base.convert("RGB")
