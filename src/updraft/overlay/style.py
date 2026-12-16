"""Colors for the marks, per theme. Status colors come from design/tokens.css."""

from __future__ import annotations

from dataclasses import dataclass

from updraft.types import Risk

RGB = tuple[int, int, int]


@dataclass(frozen=True)
class Palette:
    safe: RGB
    review: RGB
    blocked: RGB
    pill_fill: RGB
    pill_text: RGB
    badge_text: RGB

    def risk_color(self, risk: Risk) -> RGB:
        if risk == Risk.REVIEW:
            return self.review
        if risk == Risk.BLOCKED:
            return self.blocked
        return self.safe


# The ring colours and ink of DESIGN.md ("The One Meaning Rule").
DARK = Palette(
    safe=(31, 191, 107),
    review=(255, 159, 28),
    blocked=(255, 77, 109),
    pill_fill=(13, 15, 26),
    pill_text=(244, 245, 250),
    badge_text=(255, 255, 255),
)

LIGHT = Palette(
    safe=(18, 168, 90),
    review=(240, 140, 0),
    blocked=(240, 54, 90),
    pill_fill=(13, 15, 26),
    pill_text=(244, 245, 250),
    badge_text=(255, 255, 255),
)

PALETTES = {"dark": DARK, "light": LIGHT}


def palette_for(theme: str) -> Palette:
    return PALETTES.get(theme, DARK)
