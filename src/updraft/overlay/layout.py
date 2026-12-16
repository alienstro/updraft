"""Sizes shared by the image renderer and the live macOS window, in design pixels."""

from __future__ import annotations

BOX_PAD = 8          # the gap between an action box and its ring
BOX_RADIUS = 12
RING_RADIUS = 38     # the ring around a point without a box
RING_WIDTH = 4
HALO_WIDTH = 9
BADGE_RADIUS = 18
BADGE_STROKE = 3
FONT_SIZE = 22       # the smallest text on the overlay
TITLE_SIZE = 30

CARD_W = 400
CARD_TOP = 110
CARD_RIGHT = 40
CARD_BORDER = 4
CARD_RADIUS = 18
CARD_SHADOW = 6
KEY_LEFT = 40
KEY_BOTTOM = 32

Box = tuple[int, int, int, int]


def to_screen_points(x: float, y: float, frame_size: tuple[int, int],
                     screen_size: tuple[float, float]) -> tuple[float, float]:
    """Map a pixel of the captured frame to a point of the screen (window units)."""
    fw, fh = frame_size
    sw, sh = screen_size
    return (x * sw / fw, y * sh / fh)


def card_origin(frame_width: int, scale: float = 1.0) -> tuple[int, int]:
    """Top-left corner of the status card, at the top right of the frame."""
    x = frame_width - round((CARD_RIGHT + CARD_W) * scale)
    return (max(0, x), round(CARD_TOP * scale))
