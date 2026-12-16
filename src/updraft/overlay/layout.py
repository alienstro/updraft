"""Sizes shared by the image renderer and the live macOS window, in design pixels."""

from __future__ import annotations

BOX_PAD = 8          # the gap between an action box and its ring
BOX_RADIUS = 10
RING_RADIUS = 38     # the ring around a point without a box
RING_WIDTH = 3
HALO_WIDTH = 8
BADGE_RADIUS = 17
BADGE_STROKE = 3
FONT_SIZE = 20       # the smallest text on the overlay
TEXT_SIZE = 21       # the body text of the card
TITLE_SIZE = 30

CARD_W = 408
CARD_TOP = 110
CARD_RIGHT = 40
CARD_BORDER = 1
CARD_RADIUS = 14
CARD_SHADOW = 6      # the room that the placement keeps for the shadow
KEY_LEFT = 40
KEY_BOTTOM = 32
RING_MARGIN = 24     # the free space that the card and the key keep around a ring

Box = tuple[int, int, int, int]

# The order in which the card and the key try the corners. The first one is the default.
CARD_CORNERS = ("top-right", "top-left", "bottom-right", "bottom-left")
KEY_CORNERS = ("bottom-left", "top-right", "top-left", "bottom-right")


def corner_box(corner: str, size: tuple[int, int], frame_size: tuple[int, int],
               scale: float = 1.0) -> Box:
    """Box of a panel of `size` at a corner of the frame, such as "top-right"."""
    (w, h), (fw, fh) = size, frame_size
    x = fw - round(CARD_RIGHT * scale) - w if corner.endswith("right") else round(KEY_LEFT * scale)
    y = round(CARD_TOP * scale) if corner.startswith("top") else fh - round(KEY_BOTTOM * scale) - h
    x, y = max(0, x), max(0, y)
    return (x, y, x + w, y + h)


def touches(box: Box, others, scale: float = 1.0) -> bool:
    """True when the panel in `box`, with its shadow, touches one of the `others` boxes."""
    off = CARD_SHADOW * scale
    x0, y0, x1, y1 = box[0], box[1], box[2] + off, box[3] + off
    return any(x0 <= b[2] and b[0] <= x1 and y0 <= b[3] and b[1] <= y1 for b in others)


def to_screen_points(x: float, y: float, frame_size: tuple[int, int],
                     screen_size: tuple[float, float]) -> tuple[float, float]:
    """Map a pixel of the captured frame to a point of the screen (window units)."""
    fw, fh = frame_size
    sw, sh = screen_size
    return (x * sw / fw, y * sh / fh)


def card_origin(frame_width: int, scale: float = 1.0) -> tuple[int, int]:
    """Top-left corner of the status card, at the top right of the frame."""
    size = (round(CARD_W * scale), 0)
    return corner_box("top-right", size, (frame_width, 0), scale)[:2]
