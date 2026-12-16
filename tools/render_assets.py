"""Render the README images from the HTML pages in tools/assets/ with headless Chromium.

Usage: .venv/bin/python tools/render_assets.py [--out assets] [--frames-dir runs/gif]

Needs the optional extra: pip install -e ".[assets]" && playwright install chromium
App screens come from `updraft shot NAME`, not from this script.
"""

from __future__ import annotations

import argparse
from pathlib import Path

PAGES_DIR = Path(__file__).resolve().parent / "assets"
ROOT = PAGES_DIR.parents[1]
# The hero and the GIF frame real app frames, which `updraft demo` writes to runs/.
DEMO_FRAMES = ["states/empty.png", "states/confirm.png",
               "steps/step-01.png", "steps/step-02.png", "steps/step-03.png"]


def ensure_demo_frames() -> None:
    """Run the offline demo once when runs/ lacks a frame that a page links to."""
    runs = ROOT / "runs"
    if all((runs / name).is_file() for name in DEMO_FRAMES):
        return
    from updraft.cli.main import main as updraft_main
    updraft_main(["demo", "--out", str(runs)])
SCALE = 2
GIF_STEPS = 5
# Repeat count of each step. Review and stop frames hold longer: 40 frames at 10 fps run 4 s.
GIF_HOLD = [8, 8, 8, 10, 14]   # empty, steps 1 to 3 of the dry run, then the live confirm card
GIF_FRAMES = sum(GIF_HOLD)
GIF_SIZE = (960, 656)

# (page file, output name, theme or None, viewport width, viewport height, transparent)
IMAGES = [
    ("logo.html", "updraft-logo-light.png", "light", 720, 200, True),
    ("logo.html", "updraft-logo-dark.png", "dark", 720, 200, True),
    # Opaque logo for the README: it reads on light and dark pages, and needs no <picture> tag,
    # which the GitHub mobile app does not render.
    ("logo.html", "updraft-logo-card.png", "dark", 720, 200, False),
    ("hero.html", "updraft-readme-hero-light.png", "light", 1600, 840, False),
    ("hero.html", "updraft-readme-hero-dark.png", "dark", 1600, 840, False),
    ("how-it-works.html", "updraft-feature-how-it-works.png", None, 1600, 900, False),
    ("modes.html", "updraft-feature-modes.png", None, 1600, 560, False),
    ("compare.html", "updraft-feature-compare.png", None, 1600, 780, False),
]


def output_names() -> list[str]:
    return [name for _, name, *_ in IMAGES]


def set_theme(page, theme: str) -> None:
    """Set the theme and the matching backdrop image, then wait for the image."""
    page.evaluate(
        """(t) => {
            document.documentElement.dataset.theme = t;
            const img = document.getElementById('backdrop');
            if (img) {
                img.src = img.src.replace(/backdrop-(dark|light)/, 'backdrop-' + t);
                return img.decode();
            }
        }""",
        theme,
    )


def settle(page) -> None:
    """Wait for the fonts and decode each image before a screenshot."""
    page.wait_for_function("document.fonts.status==='loaded'")
    page.evaluate("Promise.all([...document.images].map((i) => i.decode()))")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="assets")
    ap.add_argument("--frames-dir", default="runs/gif")
    args = ap.parse_args()
    out, frames = Path(args.out), Path(args.frames_dir)
    out.mkdir(parents=True, exist_ok=True)
    frames.mkdir(parents=True, exist_ok=True)

    ensure_demo_frames()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('Playwright is missing. Run: pip install -e ".[assets]" && playwright install chromium')
        return 1

    with sync_playwright() as p:
        browser = p.chromium.launch()
        for page_file, name, theme, w, h, transparent in IMAGES:
            ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=SCALE)
            page = ctx.new_page()
            page.goto((PAGES_DIR / page_file).as_uri())
            if theme:
                set_theme(page, theme)
            if transparent:
                page.evaluate("document.documentElement.classList.add('transparent')")
            settle(page)
            page.screenshot(path=str(out / name), omit_background=transparent)
            ctx.close()

        for old in frames.glob("f-*.png"):
            old.unlink()
        w, h = GIF_SIZE
        ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=SCALE)
        page = ctx.new_page()
        n = 0
        for step, hold in enumerate(GIF_HOLD):
            page.goto(f"{(PAGES_DIR / 'gif.html').as_uri()}#{step}")
            page.reload()
            settle(page)
            first = frames / f"f-{n:03d}.png"
            page.screenshot(path=str(first))
            n += 1
            for _ in range(hold - 1):
                (frames / f"f-{n:03d}.png").write_bytes(first.read_bytes())
                n += 1
        ctx.close()
        browser.close()
    print(f"wrote {len(IMAGES)} images to {out} and {GIF_FRAMES} GIF frames to {frames}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
