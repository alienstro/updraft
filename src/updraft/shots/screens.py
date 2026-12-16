"""App screens with fake data, each a rounded panel drawn on the fake desktop."""

from __future__ import annotations

from PIL import Image, ImageDraw

from updraft.overlay.card import paint_sample
from updraft.overlay.style import palette_for
from updraft.shots.stage import STAGE_H, STAGE_W, THEMES, font, render_desktop

RISK_COLORS = {"safe": (52, 199, 89), "review": (255, 159, 10), "blocked": (255, 69, 58)}
MODEL_NAME = "anthropic:claude-sonnet-5-5"
SCREENS = ["popover", "onboarding", "states", "confirm", "stage"]


def _panel(img: Image.Image, box: tuple[int, int, int, int], theme: str) -> ImageDraw.ImageDraw:
    t = THEMES[theme]
    x0, y0, x1, y1 = box
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([x0 + 6, y0 + 12, x1 + 6, y1 + 12], 22,
                                             fill=(0, 0, 0, 90))
    img.paste(Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB"))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, 22, fill=t["win"], outline=t["btn"], width=2)
    return d


def _pill(d, xy, text, fill, fg=(255, 255, 255), size=13) -> int:
    x, y = xy
    f = font(size)
    w = int(d.textlength(text, font=f)) + 22
    d.rounded_rectangle([x, y, x + w, y + 26], 13, fill=fill)
    d.text((x + w / 2, y + 13), text, font=f, fill=fg, anchor="mm")
    return w


def _popover(img, theme):
    t = THEMES[theme]
    box = (STAGE_W - 460, 40, STAGE_W - 40, 400)
    d = _panel(img, box, theme)
    x, y = box[0] + 24, box[1] + 22
    d.text((x, y + 8), "Updraft", font=font(22), fill=t["text"], anchor="lm")
    _pill(d, (box[2] - 130, y - 2), "Dry run", t["accent"])
    d.rounded_rectangle([x, y + 44, box[2] - 24, y + 150], 12, fill=t["body"])
    d.text((x + 14, y + 62), "Task", font=font(12), fill=t["muted"], anchor="lm")
    d.text((x + 14, y + 92), "open Notes and send today's checklist", font=font(15),
           fill=t["text"], anchor="lm")
    d.text((x + 14, y + 118), "to the team", font=font(15), fill=t["text"], anchor="lm")
    my = y + 170
    d.ellipse([x, my, x + 44, my + 44], fill=(255, 69, 58))
    d.rounded_rectangle([x + 16, my + 10, x + 28, my + 28], 6, fill=(255, 255, 255))
    d.text((x + 58, my + 14), "Listening", font=font(15), fill=t["text"], anchor="lm")
    d.text((x + 58, my + 34), "Mic is on. Say \"stop\" to stop.", font=font(12),
           fill=t["muted"], anchor="lm")
    d.text((x, my + 76), "Model", font=font(12), fill=t["muted"], anchor="lm")
    d.text((x, my + 98), MODEL_NAME, font=font(15), fill=t["text"], anchor="lm")
    d.rounded_rectangle([box[2] - 150, my + 70, box[2] - 24, my + 106], 10, fill=t["accent"])
    d.text((box[2] - 87, my + 88), "Plan it", font=font(15), fill=(255, 255, 255), anchor="mm")


def _onboarding(img, theme):
    t = THEMES[theme]
    box = (STAGE_W // 2 - 300, 150, STAGE_W // 2 + 300, 700)
    d = _panel(img, box, theme)
    x = box[0] + 40
    d.text((x, box[1] + 56), "Welcome to Updraft", font=font(28), fill=t["text"], anchor="lm")
    d.text((x, box[1] + 94), "Three permissions let it see and act. You stay in control.",
           font=font(14), fill=t["muted"], anchor="lm")
    rows = [("Screen Recording", "So it can see the screen", True),
            ("Accessibility", "So it can click and type after you confirm", True),
            ("Microphone", "So you can speak your task", False)]
    for i, (name, why, ok) in enumerate(rows):
        top = box[1] + 140 + i * 100
        d.rounded_rectangle([x, top, box[2] - 40, top + 84], 14, fill=t["body"])
        col = RISK_COLORS["safe"] if ok else RISK_COLORS["review"]
        d.ellipse([x + 18, top + 26, x + 50, top + 58], fill=col)
        d.text((x + 34, top + 42), "✓" if ok else "!", font=font(18),
               fill=(255, 255, 255), anchor="mm")
        d.text((x + 70, top + 28), name, font=font(17), fill=t["text"], anchor="lm")
        d.text((x + 70, top + 54), why, font=font(13), fill=t["muted"], anchor="lm")
        _pill(d, (box[2] - 40 - 130, top + 29), "Granted" if ok else "Grant access", col)


def _states(img, theme):
    t = THEMES[theme]
    box = (STAGE_W // 2 - 380, 150, STAGE_W // 2 + 380, 700)
    d = _panel(img, box, theme)
    x = box[0] + 40
    d.text((x, box[1] + 48), "What Updraft is doing", font=font(24), fill=t["text"], anchor="lm")
    states = [("Listening", "Hearing your task", (10, 132, 255)),
              ("Planning", "Looking at the screen", (175, 82, 222)),
              ("Waiting for confirm", "Showing the ring, asking you", RISK_COLORS["review"]),
              ("Acting", "Clicking the confirmed step", RISK_COLORS["safe"]),
              ("Stopped", "Esc twice, or you moved the mouse", RISK_COLORS["blocked"])]
    for i, (name, note, col) in enumerate(states):
        top = box[1] + 92 + i * 80
        d.rounded_rectangle([x, top, box[2] - 40, top + 66], 14, fill=t["body"])
        d.ellipse([x + 18, top + 21, x + 42, top + 45], fill=col)
        d.text((x + 62, top + 23), name, font=font(17), fill=t["text"], anchor="lm")
        d.text((x + 62, top + 45), note, font=font(13), fill=t["muted"], anchor="lm")


def _confirm(img, theme):
    from updraft.shots.stage import DEMO_TARGETS

    t = THEMES[theme]
    p = DEMO_TARGETS["send"]
    r = 34
    d0 = ImageDraw.Draw(img)
    d0.ellipse([p.x - r, p.y - r, p.x + r, p.y + r], outline=RISK_COLORS["review"], width=5)
    box = (STAGE_W // 2 - 20, 300, STAGE_W // 2 + 400, 620)
    d = _panel(img, box, theme)
    x = box[0] + 28
    d.text((x, box[1] + 38), "Confirm step 4", font=font(22), fill=t["text"], anchor="lm")
    _pill(d, (box[2] - 110, box[1] + 25), "Review", RISK_COLORS["review"])
    d.text((x, box[1] + 90), "Click the Send button", font=font(17), fill=t["text"], anchor="lm")
    d.text((x, box[1] + 122), "at (%d, %d)" % (p.x, p.y), font=font(14), fill=t["muted"],
           anchor="lm")
    d.text((x, box[1] + 156), "This sends your note to the team.", font=font(14),
           fill=t["text"], anchor="lm")
    d.text((x, box[1] + 180), "Sending cannot be undone.", font=font(14),
           fill=t["muted"], anchor="lm")
    d.rounded_rectangle([x, box[1] + 232, x + 160, box[1] + 276], 12, fill=t["btn"])
    d.text((x + 80, box[1] + 254), "No (default)", font=font(15), fill=t["text"], anchor="mm")
    d.rounded_rectangle([x + 180, box[1] + 232, x + 340, box[1] + 276], 12, fill=t["accent"])
    d.text((x + 260, box[1] + 254), "Yes, run it", font=font(15), fill=(255, 255, 255),
           anchor="mm")


_DRAW = {"popover": _popover, "onboarding": _onboarding, "states": _states,
         "confirm": _confirm, "stage": None}


def render_screen(name: str, theme: str = "dark") -> Image.Image:
    if name not in _DRAW:
        raise ValueError("unknown screen %r; choose one of %s" % (name, ", ".join(SCREENS)))
    img = render_desktop(STAGE_W, STAGE_H, theme)
    if _DRAW[name]:
        _DRAW[name](img, theme)
    marked = img.convert("RGBA")
    paint_sample(marked, palette_for(theme))
    return marked.convert("RGB")
