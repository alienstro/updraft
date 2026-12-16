import sys
from unittest.mock import MagicMock

import pytest
from PIL import Image

from updraft.imaging import frame_from_image
from updraft.overlay import ImageOverlay, NullOverlay, make_live_overlay, render_marks
from updraft.overlay import card, macos
from updraft.overlay.card import STATES, key_box, step_text
from updraft.overlay.layout import card_origin, to_screen_points
from updraft.overlay.macos import MacOverlay, live_layer
from updraft.overlay.render import ring_rect
from updraft.overlay.style import DARK, LIGHT
from updraft.types import Action, ActionKind, Mode, Point, Risk, SafetyDecision

W, H = 1000, 700
PLAIN = (200, 200, 200)


def make_frame():
    img = Image.new("RGB", (W, H), PLAIN)
    return frame_from_image(img, timestamp=1.0)


def dec(kind=ActionKind.CLICK, target=None, risk=Risk.SAFE, label="Button", box=None):
    return SafetyDecision(Action(kind, target=target, label=label, box=box), risk, "ok")


def close(a, b, tol=40):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def has_color(img, box, color):
    return any(close(px, color, 6) for px in img.crop(box).get_flattened_data())


def test_size_and_input_unchanged():
    frame = make_frame()
    before = bytes(frame.png)
    out = render_marks(frame, [dec(target=Point(300, 350))])
    assert out.size == (W, H) and out.mode == "RGB"
    assert frame.png == before


def test_status_colors_match_tokens():
    # The ring colours of design/tokens.css, dark and light.
    assert (DARK.safe, DARK.review, DARK.blocked) == ((0x1F, 0xBF, 0x6B), (0xFF, 0x9F, 0x1C), (0xFF, 0x4D, 0x6D))
    assert (LIGHT.safe, LIGHT.review, LIGHT.blocked) == ((0x12, 0xA8, 0x5A), (0xF0, 0x8C, 0x00), (0xF0, 0x36, 0x5A))


@pytest.mark.parametrize("risk", list(Risk))
def test_point_gets_a_circle_of_radius_38_with_halo(risk):
    out = render_marks(make_frame(), [dec(target=Point(300, 350), risk=risk)])
    color = DARK.risk_color(risk)
    for dx, dy in [(38, 0), (-38, 0), (0, 38)]:
        assert close(out.getpixel((300 + dx, 350 + dy)), color)
    assert close(out.getpixel((300 + 41, 350)), DARK.halo)
    assert out.getpixel((300, 350)) == PLAIN


def test_box_gets_a_ring_8px_outside_with_the_badge_on_its_corner():
    decision = dec(target=Point(350, 320), box=(300, 300, 100, 40), risk=Risk.REVIEW)
    box, radius, badge = ring_rect(decision.action)
    assert box == (292, 292, 408, 348) and radius == 12 and badge == (292, 292)
    out = render_marks(make_frame(), [decision])
    for point in [(292, 320), (408, 320), (350, 348)]:
        assert close(out.getpixel(point), DARK.review)
    assert close(out.getpixel((292 - 13, 292)), DARK.review)     # badge fill, left of the number
    assert out.getpixel((350, 320)) == PLAIN


def test_only_the_current_step_gets_a_ring():
    decs = [dec(target=Point(200, 350)), dec(target=Point(400, 350), risk=Risk.REVIEW)]
    out = render_marks(make_frame(), decs, mode=Mode.LIVE, state="confirm", done=1)
    assert out.getpixel((200 + 38, 350)) == PLAIN
    assert close(out.getpixel((400 + 38, 350)), DARK.review)


def test_mark_numbers_start_at_the_plan_step(monkeypatch):
    texts = spy_text(monkeypatch)
    render_marks(make_frame(), [dec(target=Point(300, 350))], start=3)
    assert texts.count("3") == 2      # the mark badge and the step list
    assert "1" not in texts


def test_card_sits_top_right_and_key_bottom_left():
    out = render_marks(make_frame(), [])
    x, y = card_origin(W)
    assert (x, y) == (W - 440, 110)
    assert close(out.getpixel((x + 1, y + 60)), DARK.fg)        # ink line border
    assert close(out.getpixel((x + 10, y + 60)), DARK.surface)
    kb = key_box((W, H))
    assert kb[0] == 40 and kb[3] == H - 32
    for risk in Risk:                                           # all three key lines
        assert has_color(out, kb, DARK.risk_color(risk))


STOP = "Esc Esc, or a mouse move, takes back control."
NEXT = "Next: add --live. Each step then waits for your yes."
CARD_TEXT = {
    "main": ("Dry run: no clicks", [NEXT, STOP]),
    "empty": ("Dry run: waiting",
              ["No task yet. Say it, or type it in the terminal.",
               "updraft run: dry run, clicks nothing", "--live asks before each step",
               "--confirm risky asks only for review steps", STOP]),
    "busy": ("Dry run: planning", ["Asking the model for step 2…", STOP]),
    "error": ("Stopped: step 1 is blocked", ["This step never runs."]),
    "confirm": ("Dry run: step 1 waits",
                ["Answer in the terminal:", "y run · n stop", "Esc Esc stop"]),
    "done": ("Done: 0 steps ran", [NEXT, STOP]),
}


def spy_text(monkeypatch):
    texts = []
    real = card.ImageDraw.ImageDraw.text

    def spy(self, xy, text, *args, **kwargs):
        texts.append(text)
        return real(self, xy, text, *args, **kwargs)

    monkeypatch.setattr(card.ImageDraw.ImageDraw, "text", spy)
    return texts


@pytest.mark.parametrize("state", STATES)
@pytest.mark.parametrize("theme", ["dark", "light"])
def test_each_state_draws_a_card(state, theme, monkeypatch):
    texts = spy_text(monkeypatch)
    render_marks(make_frame(), [dec(target=Point(100, 350))], theme, state=state,
                 task="open Notes " + "x" * 80)
    drawn = " ".join(texts)       # the card wraps long lines
    title, hints = CARD_TEXT[state]
    assert title in drawn
    for hint in hints:
        assert hint in drawn


def test_unknown_state_is_an_error():
    with pytest.raises(ValueError):
        render_marks(make_frame(), [], state="nope")


def test_titles_and_hints_match_the_design():
    assert card.title_for("main", Mode.DRY_RUN, 1) == "Dry run: no clicks"
    assert card.title_for("confirm", Mode.LIVE, 3) == "Live: step 3 waits"
    assert card.hints_for("confirm", Mode.LIVE, 3)[1] == "y run · n stop"
    assert list(card.KEY_TEXT.values()) == [
        "Safe: low risk", "Review: always waits for your yes", "Blocked: never runs"]


def test_step_text():
    assert step_text(Action(ActionKind.CLICK, label="Send button")) == "Click Send"
    assert step_text(Action(ActionKind.TYPE, label="the checklist")) == "Type the checklist"
    assert step_text(Action(ActionKind.KEY, keys=("cmd", "n"))) == "Press cmd+n"


def test_live_layer_is_transparent_and_scales_to_screen_points():
    frame = frame_from_image(Image.new("RGB", (2000, 1400), PLAIN))
    layer = live_layer(frame, [dec(target=Point(600, 700))], (1000, 700))
    assert layer.mode == "RGBA" and layer.size == (2000, 1400)
    assert layer.getpixel((600, 700))[3] == 0
    assert close(layer.getpixel((600 + 76, 700))[:3], DARK.safe)     # radius 38 points at 2x


def test_image_overlay_writes_numbered_files(tmp_path):
    out_dir = tmp_path / "nested" / "marks"
    ov = ImageOverlay(out_dir, task="open Notes")
    frame = make_frame()
    ov.show(frame, [dec(target=Point(100, 350))])
    ov.show(frame, [dec(target=Point(200, 350), risk=Risk.BLOCKED)])
    ov.show(frame, [dec(kind=ActionKind.DONE, label="")])
    ov.clear()
    assert sorted(p.name for p in out_dir.iterdir()) == ["step-01.png", "step-02.png", "step-03.png"]
    assert ov.last_path == out_dir / "step-03.png"
    assert Image.open(ov.last_path).size == (W, H)


def mock_appkit(monkeypatch):
    class NSView:
        @classmethod
        def alloc(cls):
            return MagicMock()

    appkit = MagicMock()
    appkit.NSView = NSView
    monkeypatch.setitem(sys.modules, "AppKit", appkit)
    monkeypatch.setitem(sys.modules, "Foundation", MagicMock())
    return appkit


def test_live_window_is_not_in_screen_captures(monkeypatch):
    appkit = mock_appkit(monkeypatch)
    ov = MacOverlay()
    ov._ensure_window()
    ov._window.setSharingType_.assert_called_once_with(appkit.NSWindowSharingNone)


def test_live_done_card_counts_the_steps_that_ran(monkeypatch):
    mock_appkit(monkeypatch)
    calls = []

    def layer(frame, decisions, screen_size, theme, **options):
        calls.append(options)
        return Image.new("RGBA", (1, 1))

    monkeypatch.setattr(macos, "live_layer", layer)
    ov = MacOverlay(task="open Notes")
    ov.show(make_frame(), [dec(target=Point(100, 350))])
    ov.task = "send the list"
    ov.show(make_frame(), [dec(kind=ActionKind.DONE, label="")])
    assert (calls[-1]["state"], calls[-1]["done"]) == ("done", 1)
    assert calls[-1]["task"] == "send the list"
    assert card.title_for("done", Mode.LIVE, 1) == "Done: 1 step ran"
    assert card.title_for("done", Mode.LIVE, 3) == "Done: 3 steps ran"


def record_layers(monkeypatch):
    mock_appkit(monkeypatch)
    calls = []

    def layer(frame, decisions, screen_size, theme, **options):
        calls.append(dict(options, size=(frame.width, frame.height), steps=list(decisions)))
        return Image.new("RGBA", (1, 1))

    monkeypatch.setattr(macos, "live_layer", layer)
    return calls


def test_live_shows_empty_then_busy_and_redraws_after_a_step(monkeypatch):
    calls = record_layers(monkeypatch)
    ov = MacOverlay(task="open Notes")
    ov.waiting()
    ov.busy()
    ov.show(make_frame(), [dec(target=Point(100, 350))])
    ov.busy()
    assert [c["state"] for c in calls] == ["empty", "busy", "confirm", "busy"]
    assert (calls[-1]["done"], len(calls[-1]["steps"])) == (1, 1)    # no ring is left
    assert calls[-1]["size"] == (W, H)
    texts = spy_text(monkeypatch)
    render_marks(make_frame(), calls[-1]["steps"], mode=Mode.LIVE, state="busy", done=1)
    assert "Asking the model for step 2…" in " ".join(texts)


def test_live_error_card_does_not_count_an_unfinished_step(monkeypatch):
    calls = record_layers(monkeypatch)
    ov = MacOverlay()
    ov.show(make_frame(), [dec(target=Point(100, 350))])
    ov.fail("OSError: no screen")
    assert (calls[-1]["state"], calls[-1]["done"]) == ("error", 0)
    assert calls[-1]["error"] == "OSError: no screen"


def test_live_hold_keeps_the_card_for_3_seconds(monkeypatch):
    record_layers(monkeypatch)
    ov = MacOverlay()
    waits = []
    monkeypatch.setattr(ov, "_pump", lambda seconds=0.05: waits.append(seconds))
    ov.waiting()
    ov.hold()
    assert waits[-1] == 3.0


def test_error_card_says_what_to_do_for_a_missing_key(monkeypatch):
    texts = spy_text(monkeypatch)
    render_marks(make_frame(), [], state="error", error="Missing ANTHROPIC_API_KEY.")
    drawn = " ".join(texts)
    for line in ["Stopped: nothing was clicked", "Missing ANTHROPIC_API_KEY.",
                 "--model ollama:llava", "Check setup: updraft doctor"]:
        assert line in drawn
    assert card.title_for("error", Mode.LIVE, 2, "boom", clean=False) == "Stopped: an error"


def test_image_overlay_lists_the_earlier_steps(tmp_path, monkeypatch):
    ov = ImageOverlay(tmp_path)
    frame = make_frame()
    ov.show(frame, [dec(target=Point(100, 350), label="New Note button")])
    texts = spy_text(monkeypatch)
    ov.show(frame, [dec(target=Point(200, 350), label="Send button")])
    drawn = " ".join(texts)
    assert "Click New Note" in drawn and "Click Send" in drawn
    assert texts.count("2") == 2 and texts.count("1") == 1    # one ring: the current step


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


@pytest.mark.parametrize("pt", [Point(0, 0), Point(W - 1, 0), Point(0, H - 1),
                                Point(W - 1, H - 1), Point(5000, 10)])
def test_marks_at_or_past_the_edges_do_not_fail(pt):
    assert render_marks(make_frame(), [dec(target=pt)]).size == (W, H)


@pytest.mark.parametrize("state, done, risk, shown", [
    ("main", 0, Risk.REVIEW, True), ("confirm", 0, Risk.REVIEW, True),
    ("main", 0, Risk.SAFE, False), ("main", 1, Risk.REVIEW, False),
])
def test_card_shows_the_reason_of_the_current_review_step(monkeypatch, state, done, risk, shown):
    from PIL import ImageDraw

    texts = []
    real = ImageDraw.ImageDraw.text

    def spy(self, xy, text, *args, **kwargs):
        texts.append(text)
        return real(self, xy, text, *args, **kwargs)

    monkeypatch.setattr(ImageDraw.ImageDraw, "text", spy)
    d = SafetyDecision(Action(ActionKind.CLICK, Point(100, 350)), risk, "Zebra reason.")
    render_marks(make_frame(), [d], state=state, done=done)
    assert ("Zebra reason." in texts) is shown


def test_a_target_under_the_default_card_place_moves_the_card():
    out = render_marks(make_frame(), [dec(target=Point(760, 300))])
    x, y = card_origin(W)
    assert out.getpixel((x + 1, y + 60)) == PLAIN              # the card left the top right
    assert close(out.getpixel((41, y + 60)), DARK.fg)          # and went to the top left
    assert close(out.getpixel((760 + 38, 300)), DARK.safe)


def test_a_ring_that_fills_the_screen_is_painted_over_the_card_and_the_key():
    out = render_marks(make_frame(), [dec(box=(20, 200, W - 250, H - 260))])
    assert close(out.getpixel((600, 192)), DARK.safe)          # inside the card area
    assert close(out.getpixel((100, H - 52)), DARK.safe)       # inside the key area
