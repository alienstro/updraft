"""Pure geometry shared by the image renderer and the live macOS window."""

from __future__ import annotations

from typing import Sequence

RING_RADIUS = 28
RING_WIDTH = 4
BADGE_RADIUS = 11
MARGIN = 6
PILL_PAD_X = 10
PILL_PAD_Y = 5
PILL_GAP = 6
FONT_SIZE = 14
BADGE_OFFSET = round(RING_RADIUS * 0.7071)

Box = tuple[int, int, int, int]


def to_screen_points(x: float, y: float, frame_size: tuple[int, int],
                     screen_size: tuple[float, float]) -> tuple[float, float]:
    """Map a pixel of the captured frame to a point of the screen (window units)."""
    fw, fh = frame_size
    sw, sh = screen_size
    return (x * sw / fw, y * sh / fh)


def pill_box(frame_size: tuple[int, int], anchor: tuple[int, int] | None,
             text_size: tuple[int, int]) -> Box:
    """Box (x0, y0, x1, y1) of the label pill, always inside the frame."""
    w, h = frame_size
    pw = min(text_size[0] + 2 * PILL_PAD_X, w - 2 * MARGIN)
    ph = min(text_size[1] + 2 * PILL_PAD_Y, h - 2 * MARGIN)
    if anchor is None:
        x0 = w - MARGIN - pw
        y0 = MARGIN
    else:
        ax, ay = anchor
        x0 = ax + RING_RADIUS + 12
        if x0 + pw > w - MARGIN:
            x0 = ax - RING_RADIUS - 12 - pw
        y0 = ay - ph // 2
    x0 = max(MARGIN, min(x0, w - MARGIN - pw))
    y0 = max(MARGIN, min(y0, h - MARGIN - ph))
    return (int(x0), int(y0), int(x0 + pw), int(y0 + ph))


def corner_layout(frame_size: tuple[int, int], sizes: Sequence[tuple[int, int]],
                  more_size: tuple[int, int]) -> tuple[list[Box], Box | None, int]:
    """Stack the top-right corner pills downward.

    `sizes` are the text sizes of the pills. Returns (boxes for the pills that fit,
    box of a final "+N more" pill or None, N hidden). When some pills do not fit,
    the "+N more" pill takes the place after the last pill that fits.
    """
    h = frame_size[1]

    def stack(items: Sequence[tuple[int, int]]) -> list[Box]:
        boxes: list[Box] = []
        y_shift = 0
        for s in items:
            b = pill_box(frame_size, None, s)
            b = (b[0], b[1] + y_shift, b[2], b[3] + y_shift)
            boxes.append(b)
            y_shift += (b[3] - b[1]) + PILL_GAP
        return boxes

    n = len(sizes)
    for k in range(n, -1, -1):
        items = list(sizes[:k])
        if k < n:
            items.append(more_size)
        boxes = stack(items)
        if not boxes or boxes[-1][3] <= h - MARGIN:
            if k < n:
                return boxes[:-1], boxes[-1], n - k
            return boxes, None, 0
    return [], None, n
