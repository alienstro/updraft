"""Pure geometry shared by the image renderer and the live macOS window."""

from __future__ import annotations

from typing import Callable, Sequence

RING_RADIUS = 23  # 46 px ring
RING_WIDTH = 3
BADGE_RADIUS = 11
MARGIN = 6
PILL_PAD_X = 10
PILL_PAD_Y = 5
PILL_GAP = 6
FONT_SIZE = 14
BADGE_OFFSET = round(RING_RADIUS * 0.7071)
TAG_MARGIN = 16
TAG_GAP = 10
TAG_STEP = 24  # a tag may move outward in these steps when its first spot is busy
TAG_STEPS = 6
BUSY_MAX = 0.005  # share of non-plain pixels under a tag above which a spot counts as busy
KEY_PAD = 32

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


def ring_box(anchor: tuple[int, int]) -> Box:
    """Box around a ring, its halo and its badge."""
    ax, ay = anchor
    reach = RING_RADIUS + 4
    badge = BADGE_OFFSET + BADGE_RADIUS + 1
    return (ax - max(reach, badge), ay - max(reach, badge), ax + reach, ay + reach)


def boxes_overlap(a: Box, b: Box) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _overlap_area(a: Box, b: Box) -> int:
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def place_tags(frame_size: tuple[int, int], anchors: Sequence[tuple[int, int] | None],
               sizes: Sequence[tuple[int, int]], avoid: Sequence[Box] = (),
               busy: Callable[[Box], float] | None = None) -> list[Box | None]:
    """Pick a free box for each tag: right, left, above, then below its ring.

    A spot is free when it is inside the frame (TAG_MARGIN) and overlaps no ring, no placed
    tag and no `avoid` box. The first free spot wins; when `busy` is given, a spot whose
    busyness is above BUSY_MAX is skipped while a calmer free spot exists, so a tag does not
    cover UI text or icons. When no spot is free, the candidate
    with the least overlap wins, clamped into the frame. Entries with no anchor get None.
    """
    w, h = frame_size
    rings = [ring_box(a) for a in anchors if a is not None]
    taken: list[Box] = list(avoid) + rings

    def inside(b: Box) -> bool:
        return (b[0] >= TAG_MARGIN and b[1] >= TAG_MARGIN
                and b[2] <= w - TAG_MARGIN and b[3] <= h - TAG_MARGIN)

    def clamp(b: Box) -> Box:
        tw, th = b[2] - b[0], b[3] - b[1]
        x0 = max(TAG_MARGIN, min(b[0], w - TAG_MARGIN - tw))
        y0 = max(TAG_MARGIN, min(b[1], h - TAG_MARGIN - th))
        return (x0, y0, x0 + tw, y0 + th)

    out: list[Box | None] = []
    for anchor, (tw, th) in zip(anchors, sizes):
        if anchor is None:
            out.append(None)
            continue
        ax, ay = anchor
        rx0, ry0, rx1, ry1 = ring_box(anchor)
        sides = [(1, 0), (-1, 0), (0, -1), (0, 1)]
        base = [(rx1 + TAG_GAP, ay - th // 2), (rx0 - TAG_GAP - tw, ay - th // 2),
                (ax - tw // 2, ry0 - TAG_GAP - th), (ax - tw // 2, ry1 + TAG_GAP)]
        spots = []
        for step in range(TAG_STEPS + 1):          # nearest spot on each side first
            for (dx, dy), (x, y) in zip(sides, base):
                spots.append((x + dx * step * TAG_STEP, y + dy * step * TAG_STEP))
        cands = [(int(x), int(y), int(x) + tw, int(y) + th) for x, y in spots]
        free = [c for c in cands
                if inside(c) and not any(boxes_overlap(c, t) for t in taken)]
        chosen = None
        if free:
            chosen = free[0]
            if busy is not None and busy(chosen) > BUSY_MAX:
                chosen = min(free, key=busy)
        if chosen is None:
            # Fallback: clamp every spot into the frame and keep the least overlapping one.
            clamped = [clamp(c) for c in cands]
            chosen = min(clamped, key=lambda c: sum(_overlap_area(c, t) for t in taken))
        taken.append(chosen)
        out.append(chosen)
    return out
