"""The launch-asset script renders every image from code with fake data (writes to tmp only)."""

import importlib.util
import pathlib

from PIL import Image

from updraft.shots.screens import SCREENS

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_script():
    spec = importlib.util.spec_from_file_location("make_assets", ROOT / "tools" / "make_assets.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_cards_and_logo_render():
    m = load_script()
    for theme in ("dark", "light"):
        assert m.make_logo(theme).size == (720, 200)
    for img in (m.make_how_it_works(), m.make_modes(), m.make_compare()):
        assert img.size == (1600, 900)


def test_gif_frames_render(tmp_path):
    m = load_script()
    n = m.make_gif_frames(tmp_path)
    assert n > 20
    first = Image.open(tmp_path / "f-000.png")
    assert first.size == (960, 600)


def test_main_writes_the_named_assets(tmp_path, monkeypatch):
    m = load_script()
    monkeypatch.setattr("sys.argv", ["make_assets", "--out", str(tmp_path / "a"),
                                     "--frames-dir", str(tmp_path / "g")])
    assert m.main() == 0
    names = {p.name for p in (tmp_path / "a").iterdir()}
    for want in ("updraft-logo-dark.png", "updraft-logo-light.png",
                 "updraft-readme-hero-dark.png", "updraft-readme-hero-light.png",
                 "updraft-feature-how-it-works.png", "updraft-feature-modes.png",
                 "updraft-feature-compare.png"):
        assert want in names


def test_makefile_shots_exist():
    text = (ROOT / "Makefile").read_text()
    for name in ("popover", "onboarding", "states", "confirm"):
        assert name + ":" in text and name in SCREENS


def test_no_other_product_names_in_asset_text():
    src = (ROOT / "tools" / "make_assets.py").read_text().lower()
    for banned in ("openai", "skydive"):
        assert banned not in src
