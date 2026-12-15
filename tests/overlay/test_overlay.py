import sys

import pytest
from PIL import Image, ImageDraw

from updraft.imaging import frame_from_image
from updraft.overlay import ImageOverlay, NullOverlay, make_live_overlay, render_marks
from updraft.overlay.layout import corner_layout, pill_box, to_screen_points
from updraft.overlay.render import PILL_ALPHA, RING_RADIUS
from updraft.overlay.style import DARK
from updraft.types import Action, ActionKind, Point, Risk, SafetyDecision

W, H = 800, 500


def make_frame():
    img = Image.new("RGB", (W, H), (200, 200, 200))
    return frame_from_image(img, timestamp=1.0)


def dec(kind=ActionKind.CLICK, target=None, risk=Risk.SAFE, label="Button"):
    return SafetyDecision(Action(kind, target=target, label=label), risk, "ok")


def close(a, b, tol=40):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def test_size_and_input_unchanged():
    frame = make_frame()
    before = bytes(frame.png)
    out = render_marks(frame, [dec(target=Point(300, 250))])
    assert out.size == (W, H) and out.mode == "RGB"
    assert frame.png == before


@pytest.mark.parametrize("risk,color", [(Risk.SAFE, DARK.safe), (Risk.REVIEW, DARK.review),
                                        (Risk.BLOCKED, DARK.blocked)])
def test_ring_color(risk, color):
    out = render_marks(make_frame(), [dec(target=Point(300, 250), risk=risk)])
    for dx, dy in [(RING_RADIUS, 0), (-RING_RADIUS, 0), (0, RING_RADIUS), (0, -RING_RADIUS)]:
        assert close(out.getpixel((300 + dx, 250 + dy)), color)
    assert out.getpixel((700, 450)) == (200, 200, 200)
    assert out.getpixel((300, 250)) == (200, 200, 200)


@pytest.mark.parametrize("pt", [Point(0, 0), Point(W - 1, 0), Point(0, H - 1),
                                Point(W - 1, H - 1)])
def test_pill_inside_frame_at_corners(pt):
    text_size = (260, 18)
    box = pill_box((W, H), (pt.x, pt.y), text_size)
    assert box[0] >= 0 and box[1] >= 0 and box[2] <= W and box[3] <= H
    out = render_marks(make_frame(), [dec(target=pt, label="A fairly long label here")])
    assert out.size == (W, H)


def test_no_target_draws_corner_pill():
    out = render_marks(make_frame(), [dec(kind=ActionKind.TYPE, label="")])
    box = pill_box((W, H), None, (60, 18))
    assert box[2] > W - 100 and box[1] < 20
    assert out.getpixel((W - 6 - 2, 6 + 12)) != (200, 200, 200)
    assert out.getpixel((10, H - 10)) == (200, 200, 200)


def test_review_adds_word():
    from updraft.overlay.render import mark_text

    assert mark_text(1, dec(risk=Risk.REVIEW)).endswith("Review")
    assert "Review" not in mark_text(1, dec())


def test_image_overlay_writes_numbered_files(tmp_path):
    out_dir = tmp_path / "nested" / "marks"
    ov = ImageOverlay(out_dir)
    frame = make_frame()
    ov.show(frame, [dec(target=Point(100, 100))])
    ov.show(frame, [dec(target=Point(200, 200))])
    ov.clear()
    assert (out_dir / "step-01.png").exists()
    assert (out_dir / "step-02.png").exists()
    assert ov.last_path == out_dir / "step-02.png"
    assert Image.open(ov.last_path).size == (W, H)


def test_null_overlay():
    n = NullOverlay()
    n.show(make_frame(), [])
    n.clear()


@pytest.mark.skipif(sys.platform == "darwin", reason="Linux behavior")
def test_live_overlay_raises_on_linux():
    with pytest.raises(RuntimeError):
        make_live_overlay()


def test_to_screen_points_2x_frame():
    assert to_screen_points(200, 100, (2880, 1800), (1440, 900)) == (100.0, 50.0)
    assert to_screen_points(2880, 1800, (2880, 1800), (1440, 900)) == (1440.0, 900.0)


def test_corner_pill_fill_color_over_several_pixels():
    out = render_marks(make_frame(), [dec(kind=ActionKind.TYPE, label="")])
    y = 6 + 12
    a = PILL_ALPHA / 255
    expected = tuple(round(f * a + 200 * (1 - a)) for f in DARK.pill_fill)
    samples = [out.getpixel((W - 6 - 6 - dx, y)) for dx in range(4)]
    assert sum(close(p, expected, 10) for p in samples) >= 3


@pytest.mark.parametrize("pt", [Point(0, 0), Point(W - 1, 0), Point(0, H - 1),
                                Point(W - 1, H - 1)])
def test_rendered_pill_pixels_inside_frame(pt):
    out = render_marks(make_frame(), [dec(target=pt, label="A fairly long label here")])
    fill = [(x, y) for y in range(H) for x in range(W)
            if close(out.getpixel((x, y)), DARK.pill_fill, 6)]
    assert fill
    xs, ys = [p[0] for p in fill], [p[1] for p in fill]
    assert min(xs) >= 6 and max(xs) <= W - 6 and min(ys) >= 6 and max(ys) <= H - 6


def test_more_pill_when_corner_pills_overflow():
    boxes, more, hidden = corner_layout((W, H), [(60, 18)] * 40, (60, 18))
    assert hidden > 0 and more is not None and len(boxes) + hidden == 40
    assert more[3] <= H - 6
    out = render_marks(make_frame(), [dec(kind=ActionKind.TYPE, label="")] * 40)
    assert out.size == (W, H)
    boxes, more, hidden = corner_layout((W, H), [(60, 18)] * 2, (60, 18))
    assert more is None and hidden == 0 and len(boxes) == 2
