"""Draw rings, badges and label pills on a copy of a frame."""

from __future__ import annotations

from typing import Sequence

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from updraft.imaging import image_from_frame
from updraft.overlay.layout import (BADGE_OFFSET, BADGE_RADIUS, FONT_SIZE, MARGIN,  # noqa: F401
                                    PILL_PAD_X, PILL_PAD_Y, RING_RADIUS, RING_WIDTH,
                                    corner_layout, pill_box)
from updraft.overlay.style import Palette, palette_for
from updraft.types import Frame, Risk, SafetyDecision

SS = 4  # supersampling factor


def _font(size: int = FONT_SIZE):
    return ImageFont.load_default(size=size)


def mark_text(index: int, decision: SafetyDecision) -> str:
    action = decision.action
    parts = [str(index), action.kind.value]
    if action.label:
        parts.append(action.label)
    text = " · ".join(parts)
    if decision.risk == Risk.REVIEW:
        text += " · Review"
    return text


def _ring_patch(color, pal: Palette, number: int) -> tuple[Image.Image, int]:
    """Supersampled ring, halo and badge. Returns (RGBA patch, half size)."""
    pad = RING_RADIUS + 22
    size = 2 * pad
    big = size * SS
    c = pad * SS
    r = RING_RADIUS * SS

    halo = Image.new("RGBA", (big, big), color + (0,))
    ImageDraw.Draw(halo).ellipse([c - r, c - r, c + r, c + r],
                                 outline=color + (110,), width=12 * SS)
    halo = halo.filter(ImageFilter.GaussianBlur(3 * SS))

    layer = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    w = RING_WIDTH * SS
    ld.ellipse([c - r - w // 2, c - r - w // 2, c + r + w // 2, c + r + w // 2],
               outline=color + (255,), width=w)
    off = BADGE_OFFSET * SS
    bx, by = c - off, c - off
    br = BADGE_RADIUS * SS
    ld.ellipse([bx - br, by - br, bx + br, by + br], fill=color + (255,),
               outline=pal.pill_fill + (255,), width=SS)
    patch = Image.alpha_composite(halo, layer).resize((size, size), Image.LANCZOS)

    ImageDraw.Draw(patch).text((pad - round(off / SS), pad - round(off / SS)), str(number),
                               font=_font(13), fill=pal.badge_text + (255,), anchor="mm")
    return patch, pad


def _paste_clipped(base: Image.Image, patch: Image.Image, x: int, y: int) -> None:
    if x >= base.width or y >= base.height or x + patch.width <= 0 or y + patch.height <= 0:
        return
    base.alpha_composite(patch, dest=(max(x, 0), max(y, 0)),
                         source=(max(-x, 0), max(-y, 0)))


def render_marks(frame: Frame, decisions: Sequence[SafetyDecision],
                 theme: str = "dark") -> Image.Image:
    """Return a new RGB image: the frame with a numbered ring and label pill per action."""
    pal = palette_for(theme)
    base = image_from_frame(frame).convert("RGBA")
    font = _font()
    pills = []
    for i, decision in enumerate(decisions, start=1):
        target = decision.action.target
        color = pal.risk_color(decision.risk)
        anchor = None
        if target is not None:
            patch, pad = _ring_patch(color, pal, i)
            _paste_clipped(base, patch, target.x - pad, target.y - pad)
            anchor = (target.x, target.y)
        pills.append((anchor, mark_text(i, decision), color))

    draw = ImageDraw.Draw(base)

    def measure(text):
        bbox = draw.textbbox((0, 0), text, font=font, anchor="lt")
        return (bbox[2] - bbox[0], bbox[3] - bbox[1] + 4)

    def paint(box, text, color):
        x0, y0, x1, y1 = box
        draw.rounded_rectangle(box, radius=(y1 - y0) // 2, fill=pal.pill_fill,
                               outline=color, width=2)
        draw.text((x0 + PILL_PAD_X, (y0 + y1) / 2), text, font=font,
                  fill=pal.pill_text, anchor="lm")

    corner = []
    for anchor, text, color in pills:
        if anchor is None:
            corner.append((text, color))
        else:
            paint(pill_box(base.size, anchor, measure(text)), text, color)
    if corner:
        boxes, more_box, hidden = corner_layout(
            base.size, [measure(t) for t, _ in corner], measure("+99 more"))
        for box, (text, color) in zip(boxes, corner):
            paint(box, text, color)
        if more_box is not None:
            paint(more_box, f"+{hidden} more", pal.pill_text)
    return base.convert("RGB")
