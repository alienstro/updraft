"""Render the launch assets from code, with fake data only.

Usage: .venv/bin/python tools/make_assets.py [--out assets] [--frames-dir runs/gif]

Writes the logo, README hero, feature cards and the hook GIF frames. The GIF itself is made
from the frames with ffmpeg (see the Makefile target `assets`). App screenshots come from
`updraft shot NAME`.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from updraft.imaging import frame_from_image
from updraft.types import Action, ActionKind, Point, Risk, SafetyDecision

THEMES = {
    "dark": {"bg": (14, 17, 24), "fg": (236, 240, 246), "muted": (140, 150, 168),
             "panel": (26, 31, 42), "line": (52, 60, 78)},
    "light": {"bg": (248, 249, 252), "fg": (20, 24, 33), "muted": (96, 106, 124),
              "panel": (255, 255, 255), "line": (220, 225, 235)},
}
ACCENT = (64, 156, 255)
ACCENT2 = (122, 92, 255)
AMBER = (245, 166, 35)
RED = (235, 77, 75)
GREEN = (52, 199, 89)


def font(size: int) -> ImageFont.ImageFont:
    return ImageFont.load_default(size=size)


def text_w(draw: ImageDraw.ImageDraw, s: str, f) -> int:
    l, t, r, b = draw.textbbox((0, 0), s, font=f)
    return r - l


def logo_mark(size: int) -> Image.Image:
    """Three rising arcs inside a rounded square: an updraft."""
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # gradient rounded square
    grad = Image.new("RGBA", (s, s))
    gd = ImageDraw.Draw(grad)
    for y in range(s):
        t = y / s
        c = tuple(int(ACCENT2[i] * (1 - t) + ACCENT[i] * t) for i in range(3))
        gd.line([(0, y), (s, y)], fill=c + (255,))
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, s - 1, s - 1], radius=s // 4, fill=255)
    img.paste(grad, (0, 0), mask)
    w = s // 14
    for i, k in enumerate((0.30, 0.50, 0.70)):
        x0 = int(s * k) - s // 7
        box = [x0, int(s * 0.25) + i * s // 40, x0 + s // 3, int(s * 0.95)]
        d.arc(box, start=200, end=290, fill=(255, 255, 255, 255), width=w)
    # small ring: where it will click
    r = s // 9
    cx, cy = int(s * 0.72), int(s * 0.30)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, 255), width=w // 2)
    return img.resize((size, size), Image.LANCZOS)


def make_logo(theme: str) -> Image.Image:
    t = THEMES[theme]
    W, H = 720, 200
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mark = logo_mark(140)
    img.paste(mark, (30, 30), mark)
    d = ImageDraw.Draw(img)
    d.text((200, 52), "Updraft", font=font(84), fill=t["fg"])
    return img


def make_hero(theme: str, stage_img: Image.Image, marked: Image.Image) -> Image.Image:
    t = THEMES[theme]
    W, H = 1600, 840
    img = Image.new("RGB", (W, H), t["bg"])
    d = ImageDraw.Draw(img)
    mark = logo_mark(72)
    img.paste(mark, (80, 90), mark)
    d.text((170, 98), "Updraft", font=font(52), fill=t["fg"])
    lines = ["Tell your Mac what to do.", "See every click first."]
    for i, s in enumerate(lines):
        d.text((80, 220 + i * 74), s, font=font(60), fill=t["fg"])
    sub = ["Open source. Any model. Dry run by default.",
           "Esc twice or move the mouse to take back control."]
    for i, s in enumerate(sub):
        d.text((80, 400 + i * 42), s, font=font(28), fill=t["muted"])
    # pills
    x = 80
    for label, c in (("dry run", ACCENT), ("confirm", GREEN), ("review on send", AMBER)):
        w = text_w(d, label, font(24)) + 36
        d.rounded_rectangle([x, 520, x + w, 566], radius=23, outline=c, width=3)
        d.text((x + 18, 530), label, font=font(24), fill=c)
        x += w + 16
    # screenshot with shadow
    shot = marked.resize((760, int(760 * marked.height / marked.width)), Image.LANCZOS)
    sx, sy = 780, (H - shot.height) // 2
    shadow = Image.new("RGBA", (shot.width + 80, shot.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([40, 40, shot.width + 40, shot.height + 40],
                                             radius=18, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    img.paste(shadow, (sx - 40, sy - 24), shadow)
    m = Image.new("L", shot.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, shot.width - 1, shot.height - 1], radius=14, fill=255)
    img.paste(shot, (sx, sy), m)
    return img


def card(title: str, theme: str = "dark", W: int = 1600, H: int = 900):
    t = THEMES[theme]
    img = Image.new("RGB", (W, H), t["bg"])
    d = ImageDraw.Draw(img)
    d.text((80, 64), title, font=font(52), fill=t["fg"])
    return img, d, t


def box(d, xy, t, title, body, color):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, radius=22, fill=t["panel"], outline=color, width=3)
    d.text((x0 + 24, y0 + 22), title, font=font(30), fill=color)
    for i, line in enumerate(body):
        d.text((x0 + 24, y0 + 72 + i * 34), line, font=font(22), fill=t["muted"])


def arrow(d, a, b, color):
    d.line([a, b], fill=color, width=4)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (-0.5, 0.5):
        d.line([b, (b[0] - 16 * math.cos(ang + s), b[1] - 16 * math.sin(ang + s))], fill=color, width=4)


def make_how_it_works() -> Image.Image:
    img, d, t = card("How Updraft works")
    steps = [("1  Listen", ["You speak or type.", "It starts while", "you still talk."], ACCENT2),
             ("2  See", ["It captures the", "screen as a frame."], ACCENT),
             ("3  Plan", ["Your model picks", "one next action."], ACCENT),
             ("4  Mark", ["A ring shows where", "it will click."], ACCENT),
             ("5  Confirm", ["Nothing runs until", "you say yes. Send", "and delete pause."], AMBER),
             ("6  Act", ["Live mode only.", "Then it looks again."], GREEN)]
    bw, bh, gap = 230, 230, 28
    x = 80
    y = 220
    for i, (title, body, c) in enumerate(steps):
        box(d, (x, y, x + bw, y + bh), t, title, body, c)
        if i < len(steps) - 1:
            arrow(d, (x + bw + 2, y + bh // 2), (x + bw + gap - 2, y + bh // 2), t["muted"])
        x += bw + gap
    # loop back
    d.line([(80 + 5 * (bw + gap) + bw // 2, y + bh), (80 + 5 * (bw + gap) + bw // 2, y + bh + 60),
            (80 + bw + gap + bw // 2, y + bh + 60)], fill=t["muted"], width=4)
    arrow(d, (80 + bw + gap + bw // 2, y + bh + 60), (80 + bw + gap + bw // 2, y + bh + 4), t["muted"])
    d.text((80 + 2 * (bw + gap), y + bh + 72), "repeat until done", font=font(22), fill=t["muted"])
    # stop rail
    d.rounded_rectangle([80, 640, 1520, 800], radius=22, outline=RED, width=3, fill=t["panel"])
    d.text((110, 664), "Always on: you win", font=font(30), fill=RED)
    d.text((110, 716), "Esc twice stops the run.  Moving the mouse takes back control.  "
                       "Say \"stop\" or \"actually ...\" to change course.", font=font(22), fill=t["muted"])
    return img


def make_modes() -> Image.Image:
    img, d, t = card("Three ways to run")
    cols = [("Dry run (default)", ["Plans and marks every step.", "Saves the marked frames.",
                                   "Never clicks or types.", "", "updraft run \"...\""], ACCENT),
            ("Live, confirm each", ["Asks before every action.", "Shows the ring first.",
                                    "Esc twice stops it.", "", "updraft run --live \"...\""], GREEN),
            ("Live, confirm risky", ["Runs safe steps on its own.", "Always pauses for send,",
                                     "delete, buy and post.", "",
                                     "--live --confirm risky"], AMBER)]
    x = 80
    for title, body, c in cols:
        box(d, (x, 220, x + 450, 700), t, title, body, c)
        x += 485
    return img


def make_compare() -> Image.Image:
    img, d, t = card("Updraft compared")
    rows = [("", "Updraft", "Closed screen agents"),
            ("Open source", "Yes, MIT", "Usually not"),
            ("Models", "Any: hosted or local", "Usually the vendor's own"),
            ("Platforms", "macOS 14+", "Varies"),
            ("Price", "Free; you pay your model", "Varies"),
            ("Dry run by default", "Yes", "Varies"),
            ("Keys and data", "Your keys, no telemetry", "Usually a vendor account")]
    x0, y0, rh = 80, 200, 86
    widths = [420, 520, 520]
    for r, row in enumerate(rows):
        y = y0 + r * rh
        if r % 2 == 1:
            d.rectangle([x0, y, x0 + sum(widths), y + rh], fill=t["panel"])
        x = x0
        for c, cell in enumerate(row):
            color = t["fg"] if r == 0 or c == 0 else (ACCENT if c == 1 else t["muted"])
            d.text((x + 20, y + 28), cell, font=font(28 if r == 0 else 26), fill=color)
            x += widths[c]
    d.text((80, 820), "General categories, not a specific product. See the README for details.",
           font=font(20), fill=t["muted"])
    return img


def bubble(img: Image.Image, text: str, y: int, color=(20, 24, 33)) -> None:
    d = ImageDraw.Draw(img)
    f = font(22)
    w = text_w(d, text, f) + 40
    x = (img.width - w) // 2
    d.rounded_rectangle([x, y, x + w, y + 46], radius=23, fill=(255, 255, 255), outline=ACCENT, width=2)
    d.text((x + 20, y + 11), text, font=f, fill=color)


def make_gif_frames(out_dir: Path) -> int:
    """Frames for the hook GIF: talk, plan, marks, review pause, Esc Esc stop."""
    from updraft.core import SafetyPolicy
    from updraft.overlay import render_marks
    from updraft.cli.demo import demo_actions
    from updraft.shots.stage import render_desktop

    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("f-*.png"):
        old.unlink()
    W, H = 960, 600
    desk = render_desktop(W, H, "dark")
    frame = frame_from_image(desk)
    policy = SafetyPolicy(screen_size=(W, H))
    decisions = [policy.decide(a) for a in demo_actions() if a.kind != ActionKind.DONE]
    n = 0

    def save(img: Image.Image, repeat: int = 1) -> None:
        nonlocal n
        for _ in range(repeat):
            img.save(out_dir / f"f-{n:03d}.png")
            n += 1

    said = "open Notes and send today's checklist to the team"
    for k in range(0, len(said) + 1, 4):
        img = desk.copy()
        bubble(img, "●  " + said[:k], H - 110)
        save(img)
    shown: list[SafetyDecision] = []
    for dec in decisions:
        shown.append(dec)
        img = render_marks(frame, shown, theme="dark")
        tag = "Review: pauses before it sends" if dec.risk == Risk.REVIEW else "dry run: nothing clicked"
        bubble(img, tag, H - 110, color=(AMBER if dec.risk == Risk.REVIEW else (20, 24, 33)))
        save(img, 6)
    img = render_marks(frame, shown, theme="dark")
    bubble(img, "Esc  Esc  →  stopped. You have control.", H - 110, color=RED)
    save(img, 10)
    return n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="assets")
    ap.add_argument("--frames-dir", default="runs/gif")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    from updraft.core import SafetyPolicy
    from updraft.overlay import render_marks
    from updraft.cli.demo import demo_actions
    from updraft.shots.stage import render_desktop

    for theme in ("dark", "light"):
        make_logo(theme).save(out / f"updraft-logo-{theme}.png")
        desk = render_desktop(1440, 900, theme)
        policy = SafetyPolicy(screen_size=(1440, 900))
        decs = [policy.decide(a) for a in demo_actions() if a.target is not None]
        marked = render_marks(frame_from_image(desk), decs, theme=theme)
        make_hero(theme, desk, marked).save(out / f"updraft-readme-hero-{theme}.png")
    make_how_it_works().save(out / "updraft-feature-how-it-works.png")
    make_modes().save(out / "updraft-feature-modes.png")
    make_compare().save(out / "updraft-feature-compare.png")
    n = make_gif_frames(Path(args.frames_dir))
    print(f"wrote assets to {out} and {n} GIF frames to {args.frames_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
