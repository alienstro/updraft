"""Colors for the overlay, per theme. The values come from design/tokens.css."""

from __future__ import annotations

from dataclasses import dataclass

from updraft.types import Risk

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]


@dataclass(frozen=True)
class Palette:
    safe: RGB            # status fills: rings, badges and the current step
    review: RGB
    blocked: RGB
    safe_text: RGB       # status words on the card
    review_text: RGB
    blocked_text: RGB
    accent: RGB          # the product mark only
    bg: RGB
    surface: RGB         # cards
    surface2: RGB        # chip, keycaps and done steps
    fg: RGB
    muted: RGB
    line: RGB            # card borders and dividers
    ink: RGB             # text on status fills
    halo: RGBA           # the band under each ring
    shadows: tuple[tuple[int, int, RGBA], ...]    # (y offset, blur, color)

    def risk_color(self, risk: Risk) -> RGB:
        return {Risk.REVIEW: self.review, Risk.BLOCKED: self.blocked}.get(risk, self.safe)

    def risk_text(self, risk: Risk) -> RGB:
        return {Risk.REVIEW: self.review_text,
                Risk.BLOCKED: self.blocked_text}.get(risk, self.safe_text)


def _hex(value: str) -> RGB:
    return (int(value[1:3], 16), int(value[3:5], 16), int(value[5:7], 16))


DARK = Palette(
    safe=_hex("#5bb98b"),
    review=_hex("#e8a948"),
    blocked=_hex("#e8695c"),
    safe_text=_hex("#7ccaa2"),
    review_text=_hex("#f0bf73"),
    blocked_text=_hex("#f08a7f"),
    accent=_hex("#d97757"),
    bg=_hex("#1f1e1c"),
    surface=_hex("#2a2926"),
    surface2=_hex("#353430"),
    fg=_hex("#f3f0e8"),
    muted=_hex("#a9a49a"),
    line=_hex("#3f3d38"),
    ink=_hex("#1f1e1c"),
    halo=(20, 19, 17, 217),
    shadows=((1, 2, (0, 0, 0, 64)), (12, 32, (0, 0, 0, 82))),
)

LIGHT = Palette(
    safe=_hex("#2f8f5f"),
    review=_hex("#c98a1e"),
    blocked=_hex("#c9483a"),
    safe_text=_hex("#24774e"),
    review_text=_hex("#8f5f0e"),
    blocked_text=_hex("#a8392d"),
    accent=_hex("#c15f3c"),
    bg=_hex("#efeeeb"),
    surface=_hex("#fdfcfa"),
    surface2=_hex("#f0eee9"),
    fg=_hex("#1f1e1c"),
    muted=_hex("#6c685f"),
    line=_hex("#e2ded3"),
    ink=_hex("#1f1e1c"),
    halo=(255, 253, 248, 230),
    shadows=((1, 2, (31, 30, 28, 20)), (12, 32, (31, 30, 28, 36))),
)

PALETTES = {"dark": DARK, "light": LIGHT}


def palette_for(theme: str) -> Palette:
    return PALETTES.get(theme, DARK)
