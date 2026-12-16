"""The asset pages and the render script need no Chromium for these checks."""

import importlib.util
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = ROOT / "tools" / "assets"
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def load_script():
    spec = importlib.util.spec_from_file_location("render_assets", ROOT / "tools" / "render_assets.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_every_page_file_exists():
    m = load_script()
    for page_file, *_ in m.IMAGES:
        assert (PAGES / page_file).is_file(), page_file
    assert (PAGES / "gif.html").is_file()
    assert (PAGES / "icons.svg").is_file()


def test_pages_link_only_design_and_local_files():
    for page in PAGES.glob("*.html"):
        text = page.read_text()
        assert "http://" not in text.replace("http://www.w3.org", "") and "https://" not in text, page.name
        assert "../../design/tokens.css" in text, page.name
        for ref in re.findall(r'(?:src|href)="([^"#]+)"', text):
            if ref.startswith("../../runs/"):     # made by `updraft demo`, not kept in git
                assert ref.removeprefix("../../runs/") in load_script().DEMO_FRAMES, (page.name, ref)
            else:
                assert (page.parent / ref).resolve().exists(), (page.name, ref)
        assert not EMOJI.search(text), page.name


def test_every_readme_image_is_produced_by_the_script():
    m = load_script()
    produced = set(m.output_names())
    readme = (ROOT / "README.md").read_text()
    app_screens = set(re.findall(r"updraft-app-[a-z]+-(?:light|dark)\.png", readme))
    for path in re.findall(r"assets/(updraft-[\w-]+\.png)", readme):
        assert path in produced or path in app_screens, path


def test_scale_and_gif_frames():
    m = load_script()
    assert m.SCALE == 2 and m.GIF_STEPS == 5 and len(m.GIF_HOLD) == 5
    assert m.GIF_FRAMES == sum(m.GIF_HOLD) == 48  # 4.8 s at the 10 fps of the Makefile


def test_hero_headline_and_six_steps():
    hero = (PAGES / "hero.html").read_text()
    assert "See every click before it happens." in hero
    how = (PAGES / "how-it-works.html").read_text()
    for n, name in enumerate(["Listen", "Look", "Plan", "Point", "Ask", "Act"], 1):
        assert re.search(rf'<i>{n}</i><h2>{name}</h2>', how), name


def test_no_literal_white_in_pages():
    for page in PAGES.glob("*.html"):
        assert "#fff" not in page.read_text().lower(), page.name


def test_makefile_calls_the_script():
    text = (ROOT / "Makefile").read_text()
    assert "tools/render_assets.py" in text
    assert "make_assets" not in text


def test_demo_writes_every_frame_that_the_pages_link(tmp_path):
    from updraft.cli.main import main
    assert main(["demo", "--out", str(tmp_path)]) == 0
    for name in load_script().DEMO_FRAMES:
        assert (tmp_path / name).is_file(), name
