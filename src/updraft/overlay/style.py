"""Colors for the overlay, per theme. The values come from design/tokens.css."""

from __future__ import annotations

from dataclasses import dataclass

from updraft.types import Risk

RGB = tuple[int, int, int]


@dataclass(frozen=True)
class Palette:
    safe: RGB
    review: RGB
    blocked: RGB
    accent: RGB
    surface: RGB
    fg: RGB          # text and card outlines: the ink line colour
    muted: RGB       # hint text, and steps that already ran
    ink: RGB         # text on bright fills
    halo: RGB        # the band under each ring
    shadow: RGB

    def risk_color(self, risk: Risk) -> RGB:
        if risk == Risk.REVIEW:
            return self.review
        if risk == Risk.BLOCKED:
            return self.blocked
        return self.safe


INK: RGB = (21, 18, 42)

DARK = Palette(
    safe=(31, 191, 107),
    review=(255, 159, 28),
    blocked=(255, 77, 109),
    accent=(61, 123, 255),
    surface=(42, 38, 71),
    fg=(255, 248, 236),
    muted=(201, 194, 230),
    ink=INK,
    halo=INK,
    shadow=(0, 0, 0),
)

LIGHT = Palette(
    safe=(18, 168, 90),
    review=(240, 140, 0),
    blocked=(240, 54, 90),
    accent=(47, 107, 240),
    surface=(255, 255, 255),
    fg=INK,
    muted=(87, 80, 122),
    ink=INK,
    halo=(255, 255, 255),
    shadow=INK,
)

PALETTES = {"dark": DARK, "light": LIGHT}


def palette_for(theme: str) -> Palette:
    return PALETTES.get(theme, DARK)
