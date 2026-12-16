import pytest
from PIL import Image

from updraft.cli.main import main
from updraft.shots.screens import SCREENS, render_screen
from updraft.shots.stage import DEMO_BOXES, DEMO_TARGETS, render_desktop


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_stage_size_and_targets(theme):
    img = render_desktop(theme=theme)
    assert img.size == (1440, 900)
    assert {"dock_notes", "new_note", "note_body", "send"} <= set(DEMO_TARGETS)
    for p in DEMO_TARGETS.values():
        assert 0 <= p.x < img.width and 0 <= p.y < img.height


def test_targets_are_the_centres_of_the_boxes():
    assert DEMO_BOXES["new_note"] == (191, 163, 46, 37)
    assert DEMO_BOXES["note_body"] == (321, 217, 621, 395)
    assert DEMO_BOXES["send"] == (845, 163, 103, 37)
    for name, (x, y, w, h) in DEMO_BOXES.items():
        assert (DEMO_TARGETS[name].x, DEMO_TARGETS[name].y) == (x + w // 2, y + h // 2)


def test_stage_custom_size():
    assert render_desktop(720, 450).size == (720, 450)


@pytest.mark.parametrize("name", SCREENS)
def test_each_shot_writes_png(name, tmp_path):
    assert main(["shot", name, "--theme", "light", "--out", str(tmp_path)]) == 0
    path = tmp_path / ("updraft-app-%s-light.png" % name)
    assert Image.open(path).size == (1440, 900)


def test_unknown_shot(tmp_path):
    assert main(["shot", "nope", "--out", str(tmp_path)]) == 2
    with pytest.raises(ValueError):
        render_screen("nope")
