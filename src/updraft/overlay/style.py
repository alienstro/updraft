"""Colors for the marks, per theme."""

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


DARK = Palette(
    safe=(64, 156, 255),
    review=(255, 176, 32),
    blocked=(255, 69, 58),
    pill_fill=(28, 28, 32),
    pill_text=(240, 240, 245),
    badge_text=(255, 255, 255),
)

LIGHT = Palette(
    safe=(10, 108, 224),
    review=(214, 128, 0),
    blocked=(214, 40, 30),
    pill_fill=(250, 250, 252),
    pill_text=(28, 28, 32),
    badge_text=(255, 255, 255),
)

PALETTES = {"dark": DARK, "light": LIGHT}


def palette_for(theme: str) -> Palette:
    return PALETTES.get(theme, DARK)
