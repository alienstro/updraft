import pytest

from updraft.imaging import frame_from_image
from updraft.overlay.layout import TAG_MARGIN, boxes_overlap, place_tags, ring_box
from updraft.overlay.render import (TAG_H, _font, _text_w, key_box, render_marks,
                                    tag_text)
from updraft.overlay.style import DARK, LIGHT
from updraft.shots.stage import DEMO_TARGETS, STAGE_H, STAGE_W, render_desktop
from updraft.types import Action, ActionKind, Risk, SafetyDecision

ANCHORS = [(t.x, t.y) for t in DEMO_TARGETS.values()]
RISKS = [Risk.SAFE, Risk.SAFE, Risk.REVIEW, Risk.REVIEW]
KINDS = [ActionKind.CLICK, ActionKind.CLICK, ActionKind.TYPE, ActionKind.CLICK]


def demo_decisions():
    return [SafetyDecision(Action(k, target=t, label="Notes"), r, "ok")
            for k, t, r in zip(KINDS, DEMO_TARGETS.values(), RISKS)]


def real_sizes(decs):
    font = _font(15, 600)
    return [(14 + _text_w(font, str(i)) + 9 + _text_w(font, tag_text(d)) + 16, TAG_H)
            for i, d in enumerate(decs, start=1)]


def demo_boxes():
    decs = demo_decisions()
    key = key_box((STAGE_W, STAGE_H), decs)
    return place_tags((STAGE_W, STAGE_H), ANCHORS, real_sizes(decs), avoid=[key])


def test_demo_tags_do_not_overlap_each_other_rings_or_key():
    boxes = demo_boxes()
    rings = [ring_box(a) for a in ANCHORS]
    key = key_box((STAGE_W, STAGE_H), demo_decisions())
    for i, b in enumerate(boxes):
        for other in boxes[i + 1:]:
            assert not boxes_overlap(b, other)
        for r in rings:
            assert not boxes_overlap(b, r)
        assert not boxes_overlap(b, key)


def test_demo_tags_stay_inside_image():
    for b in demo_boxes():
        assert b[0] >= TAG_MARGIN and b[1] >= TAG_MARGIN
        assert b[2] <= STAGE_W - TAG_MARGIN and b[3] <= STAGE_H - TAG_MARGIN


@pytest.mark.parametrize("pt", [(0, 0), (STAGE_W - 1, 0), (0, STAGE_H - 1),
                                (STAGE_W - 1, STAGE_H - 1)])
def test_corner_tags_stay_inside_image(pt):
    (b,) = place_tags((STAGE_W, STAGE_H), [pt], [(250, TAG_H)])
    assert b[0] >= TAG_MARGIN and b[2] <= STAGE_W - TAG_MARGIN
    assert b[1] >= TAG_MARGIN and b[3] <= STAGE_H - TAG_MARGIN


def test_tag_goes_right_first_then_left_then_above():
    (b,) = place_tags((800, 500), [(300, 250)], [(100, TAG_H)])
    assert b[0] > 300
    (b,) = place_tags((800, 500), [(760, 250)], [(100, TAG_H)])
    assert b[2] < 760
    # A ring in the corner of a narrow frame leaves only the spot above.
    (b,) = place_tags((120, 300), [(60, 250)], [(100, TAG_H)])
    assert b[3] < 250


def test_fallback_returns_least_overlapping_candidate():
    # Two rings side by side in a small frame: tag 2 has no free spot.
    frame = (260, 120)
    anchors = [(80, 60), (180, 60)]
    sizes = [(90, TAG_H), (90, TAG_H)]
    boxes = place_tags(frame, anchors, sizes)
    first, second = boxes
    assert first is not None and second is not None
    rings = [ring_box(a) for a in anchors]
    overlap = lambda b, r: (min(b[2], r[2]) - max(b[0], r[0])) * (min(b[3], r[3]) - max(b[1], r[1]))
    # The fallback keeps the tag inside the frame and picks the smaller overlap.
    assert second[0] >= TAG_MARGIN and second[2] <= frame[0] - TAG_MARGIN
    worst = max(max(0, overlap(second, r)) if boxes_overlap(second, r) else 0 for r in rings)
    assert worst < 90 * TAG_H


def test_status_colors_match_tokens():
    # The ring colours of design/tokens.css, dark and light.
    assert (DARK.safe, DARK.review, DARK.blocked) == ((0x1F, 0xBF, 0x6B), (0xFF, 0x9F, 0x1C), (0xFF, 0x4D, 0x6D))
    assert (LIGHT.safe, LIGHT.review, LIGHT.blocked) == ((0x12, 0xA8, 0x5A), (0xF0, 0x8C, 0x00), (0xF0, 0x36, 0x5A))


def test_demo_render_draws_key_and_rings():
    frame = frame_from_image(render_desktop())
    decs = demo_decisions()
    out = render_marks(frame, decs)
    assert out.size == (STAGE_W, STAGE_H)
    kb = key_box((STAGE_W, STAGE_H), decs)
    assert kb is not None and kb[0] >= TAG_MARGIN
    assert key_box((STAGE_W, STAGE_H), []) is None
    # Key dots carry the status colours.
    for k, risk in enumerate([Risk.SAFE, Risk.REVIEW]):
        px = out.getpixel((kb[0] + 6, kb[1] + 11 + 23 * k))
        assert px == DARK.risk_color(risk)
    # A ring stroke carries the status colour (left edge of each ring).
    for t, risk in zip(DEMO_TARGETS.values(), RISKS):
        want = DARK.risk_color(risk)
        row = [out.getpixel((t.x - d, t.y)) for d in range(20, 26)]
        assert any(all(abs(a - b) <= 12 for a, b in zip(px, want)) for px in row), (t, row)
