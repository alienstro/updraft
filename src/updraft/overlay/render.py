"""Draw rings, badges and label pills on a copy of a frame."""

from __future__ import annotations

import functools
import pathlib
from typing import Sequence

from PIL import Image, ImageDraw, ImageFont

from updraft.imaging import image_from_frame
from updraft.overlay.layout import (BADGE_OFFSET, BADGE_RADIUS, FONT_SIZE, KEY_PAD,  # noqa: F401
                                    MARGIN, PILL_PAD_X, PILL_PAD_Y, RING_RADIUS, RING_WIDTH,
                                    Box, corner_layout, pill_box, place_tags)
from updraft.overlay.style import Palette, palette_for
from updraft.types import Frame, Risk, SafetyDecision

SS = 4  # supersampling factor


FONT_DIR = pathlib.Path(__file__).parent / "fonts"
TAG_H = 32
PILL_ALPHA = 235  # 0.92 of 255, from design/tokens.css
KEY_TEXT = {Risk.SAFE: "Safe: runs on its own", Risk.REVIEW: "Review: waits for your yes",
            Risk.BLOCKED: "Blocked: never runs"}


@functools.lru_cache(maxsize=None)
def _font(size: int = FONT_SIZE, weight: int = 600):
    """Inter from the package; Pillow's default font when the file is missing."""
    try:
        return ImageFont.truetype(str(FONT_DIR / f"Inter-{weight}.ttf"), size)
    except OSError:
        return ImageFont.load_default(size=size)


def tag_text(decision: SafetyDecision) -> str:
    action = decision.action
    text = action.kind.value + (" " + action.label if action.label else "")
    if decision.risk == Risk.REVIEW:
        text += " · review"
    return text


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

    halo = Image.new("RGBA", (big, big), (255, 255, 255, 0))
    hw = 3 * SS
    ImageDraw.Draw(halo).ellipse([c - r - hw - hw // 2, c - r - hw - hw // 2,
                                  c + r + hw + hw // 2, c + r + hw + hw // 2],
                                 outline=(255, 255, 255, 70), width=hw)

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
                               font=_font(13, 700), fill=pal.badge_text + (255,), anchor="mm")
    return patch, pad


def _paste_clipped(base: Image.Image, patch: Image.Image, x: int, y: int) -> None:
    if x >= base.width or y >= base.height or x + patch.width <= 0 or y + patch.height <= 0:
        return
    base.alpha_composite(patch, dest=(max(x, 0), max(y, 0)),
                         source=(max(-x, 0), max(-y, 0)))


def _text_w(font, text: str) -> int:
    return int(round(font.getlength(text)))


def _paint_tag(base: Image.Image, box: Box, number: int | None, text: str, color,
               pal: Palette) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=(y1 - y0) // 2, fill=pal.pill_fill + (PILL_ALPHA,),
                        outline=color + (255,), width=2)
    base.alpha_composite(layer)
    d = ImageDraw.Draw(base)
    x = x0 + 14
    cy = (y0 + y1) / 2
    if number is not None:
        d.text((x, cy), str(number), font=_font(15, 600), fill=color + (255,), anchor="lm")
        x += _text_w(_font(15, 600), str(number)) + 9
    d.text((x, cy), text, font=_font(15, 600), fill=pal.pill_text + (255,), anchor="lm")


def _key_lines(decisions: Sequence[SafetyDecision]) -> list[Risk]:
    used = {d.risk for d in decisions}
    return [r for r in (Risk.SAFE, Risk.REVIEW, Risk.BLOCKED) if r in used]


def key_box(frame_size: tuple[int, int], decisions: Sequence[SafetyDecision]) -> Box | None:
    """Box of the colour key at the bottom left, or None when no status is used."""
    risks = _key_lines(decisions)
    if not risks:
        return None
    font = _font(15, 500)
    width = 22 + max(_text_w(font, KEY_TEXT[r]) for r in risks)
    height = 23 * len(risks)
    x0 = KEY_PAD
    y1 = frame_size[1] - KEY_PAD
    return (x0, y1 - height, x0 + width, y1)


def _paint_key(base: Image.Image, box: Box, decisions: Sequence[SafetyDecision],
               pal: Palette) -> None:
    d = ImageDraw.Draw(base)
    font = _font(15, 500)
    for k, risk in enumerate(_key_lines(decisions)):
        cy = box[1] + 11 + 23 * k
        color = pal.risk_color(risk)
        d.ellipse([box[0], cy - 6, box[0] + 12, cy + 6], fill=color + (255,))
        d.text((box[0] + 22, cy), KEY_TEXT[risk], font=font, fill=(255, 255, 255, 255),
               anchor="lm", stroke_width=2, stroke_fill=(13, 15, 26, 140))


def render_marks(frame: Frame, decisions: Sequence[SafetyDecision],
                 theme: str = "dark") -> Image.Image:
    """Return a new RGB image: the frame with a numbered ring and a tag per action."""
    pal = palette_for(theme)
    base = image_from_frame(frame).convert("RGBA")
    font = _font(15, 600)
    entries = []
    for i, decision in enumerate(decisions, start=1):
        target = decision.action.target
        color = pal.risk_color(decision.risk)
        anchor = None
        if target is not None:
            patch, pad = _ring_patch(color, pal, i)
            _paste_clipped(base, patch, target.x - pad, target.y - pad)
            anchor = (target.x, target.y)
        entries.append((anchor, i, tag_text(decision), color))

    key = key_box(base.size, decisions)
    sizes = [(14 + _text_w(font, str(i)) + 9 + _text_w(font, text) + 16, TAG_H)
             for _, i, text, _ in entries]
    grey = base.convert("L")

    def busy(box) -> float:
        # Share of pixels that differ from the box's typical grey level: high where the box
        # covers text, icons or edges, near zero on plain wallpaper.
        data = sorted(grey.crop(box).tobytes())
        mid = data[len(data) // 2]
        return sum(1 for v in data if abs(v - mid) > 12) / len(data)

    boxes = place_tags(base.size, [e[0] for e in entries], sizes,
                       avoid=[key] if key else [], busy=busy)

    corner = []
    for box, (anchor, i, text, color) in zip(boxes, entries):
        if box is None:
            corner.append((i, text, color))
        else:
            _paint_tag(base, box, i, text, color, pal)
    if corner:
        draw = ImageDraw.Draw(base)

        def measure(t):
            bbox = draw.textbbox((0, 0), t, font=font, anchor="lt")
            return (bbox[2] - bbox[0] + 14, bbox[3] - bbox[1] + 4)

        texts = [f"{i} {t}" for i, t, _ in corner]
        cboxes, more_box, hidden = corner_layout(
            base.size, [measure(t) for t in texts], measure("+99 more"))
        for cbox, t, (_, _, color) in zip(cboxes, texts, corner):
            _paint_tag(base, cbox, None, t, color, pal)
        if more_box is not None:
            _paint_tag(base, more_box, None, f"+{hidden} more", pal.pill_text, pal)
    if key:
        _paint_key(base, key, decisions, pal)
    return base.convert("RGB")
