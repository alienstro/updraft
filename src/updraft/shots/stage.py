"""A fixed fake macOS-like desktop drawn with Pillow. Fake data only."""

from __future__ import annotations

import pathlib

from PIL import Image, ImageDraw, ImageFont

from updraft.types import Point

STAGE_W, STAGE_H = 1440, 900

MENU_H = 28
DOCK_H = 84
DOCK_ICON = 56
DOCK_GAP = 18
DOCK_APPS = ["Notes", "Mail", "Files", "Browser", "Settings"]
DOCK_Y = STAGE_H - DOCK_H + 14  # top of the icons

WIN_X, WIN_Y, WIN_W, WIN_H = 40, 110, 920, 520
TITLE_H = 40
LIST_W = 260
# (x, y, w, h), measured on the backdrop PNGs (tools/backdrop/desktop.html).
NEW_BTN = (191, 163, 46, 37)
SEND_BTN = (845, 163, 103, 37)
BODY = (321, 217, 621, 395)

FAKE_NOTES = [
    ("Team checklist", "Today"),
    ("Groceries", "Mon"),
    ("Book ideas", "Sun"),
    ("Trip plan", "Last week"),
]


def _dock_x0() -> int:
    total = len(DOCK_APPS) * DOCK_ICON + (len(DOCK_APPS) - 1) * DOCK_GAP
    return (STAGE_W - total) // 2


def _center(box: tuple[int, int, int, int]) -> Point:
    x, y, w, h = box
    return Point(x + w // 2, y + h // 2)


def _dock_icon_box(i: int) -> tuple[int, int, int, int]:
    return (_dock_x0() + i * (DOCK_ICON + DOCK_GAP), DOCK_Y, DOCK_ICON, DOCK_ICON)


DEMO_BOXES: dict[str, tuple[int, int, int, int]] = {
    "dock_notes": _dock_icon_box(0),
    "new_note": NEW_BTN,
    "note_body": BODY,
    "send": SEND_BTN,
}
DEMO_TARGETS: dict[str, Point] = {name: _center(box) for name, box in DEMO_BOXES.items()}

THEMES = {
    "dark": {
        "wall": ((24, 30, 64), (96, 60, 120)),
        "bar": (20, 20, 28),
        "bar_text": (235, 235, 240),
        "dock": (60, 62, 80),
        "win": (36, 37, 44),
        "title": (50, 51, 60),
        "side": (30, 31, 37),
        "text": (232, 232, 238),
        "muted": (150, 152, 165),
        "body": (44, 45, 54),
        "btn": (70, 72, 88),
        "accent": (64, 132, 255),
    },
    "light": {
        "wall": ((150, 190, 240), (250, 200, 170)),
        "bar": (235, 236, 242),
        "bar_text": (30, 30, 36),
        "dock": (240, 240, 247),
        "win": (252, 252, 254),
        "title": (232, 233, 238),
        "side": (242, 243, 247),
        "text": (28, 28, 34),
        "muted": (110, 112, 125),
        "body": (255, 255, 255),
        "btn": (222, 224, 232),
        "accent": (30, 100, 230),
    },
}

ICON_COLORS = [(250, 200, 60), (70, 150, 250), (90, 190, 250), (60, 190, 120), (150, 150, 165)]


def font(size: int) -> ImageFont.ImageFont:
    return ImageFont.load_default(size=size)


def _gradient(w: int, h: int, c1: tuple, c2: tuple) -> Image.Image:
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(c1, c2)))
    return img


def _text_center(d: ImageDraw.ImageDraw, box: tuple[int, int, int, int], s: str, f, fill) -> None:
    x, y, w, h = box
    d.text((x + w / 2, y + h / 2), s, font=f, fill=fill, anchor="mm")


def _backdrop(theme: str, variant: str = "") -> Image.Image | None:
    """The committed real-font backdrop for the theme, or None when the file is missing."""
    name = f"backdrop-{variant}-{theme}.png" if variant else f"backdrop-{theme}.png"
    path = pathlib.Path(__file__).parent / name
    try:
        with Image.open(path) as im:
            img = im.convert("RGB")
    except OSError:
        return None
    return img if img.size == (STAGE_W, STAGE_H) else img.resize((STAGE_W, STAGE_H), Image.LANCZOS)


def render_desktop(width: int = STAGE_W, height: int = STAGE_H, theme: str = "dark",
                   variant: str = "") -> Image.Image:
    """Draw the fake desktop. The layout is drawn at 1440x900 and scaled to the size asked.

    `variant` "typed" shows the note after the demo typed it. A missing file gives the plain one.
    """
    name = theme if theme in THEMES else "dark"
    backdrop = (_backdrop(name, variant) if variant else None) or _backdrop(name)
    if backdrop is not None:
        if (width, height) != (STAGE_W, STAGE_H):
            backdrop = backdrop.resize((width, height), Image.LANCZOS)
        return backdrop
    return _draw_desktop(width, height, theme)


def _draw_desktop(width: int, height: int, theme: str) -> Image.Image:
    """The old Pillow drawing, kept as the fallback."""
    t = THEMES.get(theme, THEMES["dark"])
    img = _gradient(STAGE_W, STAGE_H, *t["wall"])
    d = ImageDraw.Draw(img)

    # menu bar
    d.rectangle([0, 0, STAGE_W, MENU_H], fill=t["bar"])
    d.ellipse([14, 8, 28, 22], fill=t["bar_text"])
    d.text((44, MENU_H / 2), "Notes", font=font(14), fill=t["bar_text"], anchor="lm")
    for i, m in enumerate(["File", "Edit", "View"]):
        d.text((110 + i * 56, MENU_H / 2), m, font=font(13), fill=t["muted"], anchor="lm")
    d.text((STAGE_W - 20, MENU_H / 2), "9:41", font=font(14), fill=t["bar_text"], anchor="rm")

    # notes window
    d.rounded_rectangle([WIN_X, WIN_Y, WIN_X + WIN_W, WIN_Y + WIN_H], 14, fill=t["win"])
    d.rounded_rectangle([WIN_X, WIN_Y, WIN_X + WIN_W, WIN_Y + TITLE_H], 14, fill=t["title"])
    d.rectangle([WIN_X, WIN_Y + TITLE_H - 14, WIN_X + WIN_W, WIN_Y + TITLE_H], fill=t["title"])
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = WIN_X + 20 + i * 22
        d.ellipse([cx - 6, WIN_Y + 14, cx + 6, WIN_Y + 26], fill=c)
    d.text((WIN_X + WIN_W / 2, WIN_Y + TITLE_H / 2), "Notes", font=font(15),
           fill=t["text"], anchor="mm")
    d.rectangle([WIN_X, WIN_Y + TITLE_H, WIN_X + LIST_W, WIN_Y + WIN_H - 30], fill=t["side"])
    d.rounded_rectangle([WIN_X, WIN_Y + WIN_H - 60, WIN_X + LIST_W, WIN_Y + WIN_H],
                        14, fill=t["side"])

    x, y, w, h = NEW_BTN
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill=t["accent"])
    _text_center(d, NEW_BTN, "New", font(14), (255, 255, 255))
    x, y, w, h = SEND_BTN
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill=t["btn"])
    _text_center(d, SEND_BTN, "Send", font(14), t["text"])

    ly = WIN_Y + TITLE_H + 64
    for i, (title, when) in enumerate(FAKE_NOTES):
        top = ly + i * 62
        if i == 0:
            d.rounded_rectangle([WIN_X + 8, top, WIN_X + LIST_W - 8, top + 54], 8, fill=t["btn"])
        d.text((WIN_X + 22, top + 14), title, font=font(15), fill=t["text"], anchor="lm")
        d.text((WIN_X + 22, top + 38), when, font=font(12), fill=t["muted"], anchor="lm")

    bx, by, bw, bh = BODY
    d.rounded_rectangle([bx, by, bx + bw, by + bh], 10, fill=t["body"])
    d.text((bx + 16, by + 24), "Click here and start typing", font=font(14),
           fill=t["muted"], anchor="lm")

    # dock
    total = len(DOCK_APPS) * DOCK_ICON + (len(DOCK_APPS) - 1) * DOCK_GAP
    dx = _dock_x0()
    d.rounded_rectangle([dx - 20, STAGE_H - DOCK_H, dx + total + 20, STAGE_H - 8], 22,
                        fill=t["dock"])
    for i, name in enumerate(DOCK_APPS):
        bx0, by0, bw0, bh0 = _dock_icon_box(i)
        d.rounded_rectangle([bx0, by0, bx0 + bw0, by0 + bh0], 14, fill=ICON_COLORS[i])
        cx, cy = bx0 + bw0 // 2, by0 + bh0 // 2
        d.rectangle([cx - 12, cy - 12, cx + 12, cy + 12], outline=(255, 255, 255), width=3)
        d.text((cx, by0 + bh0 + 8), name, font=font(11), fill=t["bar_text"], anchor="mm")

    if (width, height) != (STAGE_W, STAGE_H):
        img = img.resize((width, height), Image.LANCZOS)
    return img
