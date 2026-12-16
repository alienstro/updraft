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


def make_frame(size=(W, H)):
    img = Image.new("RGB", size, PLAIN)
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


def test_palettes_match_tokens():
    # The values of design/tokens.css, dark and light.
    def rgb(values):
        return [tuple(bytes.fromhex(v)) for v in values.split()]

    names = ("safe review blocked safe_text review_text blocked_text "
             "bg surface surface2 fg muted line ink accent").split()
    assert [getattr(DARK, n) for n in names] == rgb(
        "5bb98b e8a948 e8695c 7ccaa2 f0bf73 f08a7f "
        "1f1e1c 2a2926 353430 f3f0e8 a9a49a 3f3d38 1f1e1c d97757")
    assert [getattr(LIGHT, n) for n in names] == rgb(
        "2f8f5f c98a1e c9483a 24774e 8f5f0e a8392d "
        "efeeeb fdfcfa f0eee9 1f1e1c 6c685f e2ded3 1f1e1c c15f3c")
    assert (DARK.halo, LIGHT.halo) == ((20, 19, 17, 217), (255, 253, 248, 230))


@pytest.mark.parametrize("risk", list(Risk))
def test_point_gets_a_circle_of_radius_38_with_halo(risk):
    out = render_marks(make_frame(), [dec(target=Point(300, 350), risk=risk)])
    color = DARK.risk_color(risk)
    for dx, dy in [(38, 0), (-38, 0), (0, 38)]:
        assert close(out.getpixel((300 + dx, 350 + dy)), color)
    assert close(out.getpixel((300 + 41, 350)), DARK.halo[:3])
    assert out.getpixel((300, 350)) == PLAIN


def test_box_gets_a_ring_8px_outside_with_the_badge_on_its_corner():
    decision = dec(target=Point(350, 320), box=(300, 300, 100, 40), risk=Risk.REVIEW)
    box, radius, badge = ring_rect(decision.action)
    assert box == (292, 292, 408, 348) and radius == 10 and badge == (292, 292)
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
    assert (x, y) == (W - 448, 110)
    assert close(out.getpixel((x, y + 60)), DARK.line, 6)       # 1 px line border
    assert close(out.getpixel((x + 10, y + 60)), DARK.surface)
    kb = key_box((W, H))
    assert kb[0] == 40 and kb[3] == H - 32
    for risk in Risk:                                           # all three key lines
        assert has_color(out, kb, DARK.risk_color(risk))


STOP = ["Esc Esc", "Take back control", "A mouse move also takes back control."]
CARD_TEXT = {
    "main": ("Plan ready: 1 step",
             ["Nothing was clicked. Add", "--live", "waits for your yes.", *STOP]),
    "empty": ("Waiting for a task",
              ["Say the task, or type it in the terminal.", "updraft run", "plans and clicks",
               "--live --confirm risky", "review steps", *STOP]),
    "busy": ("Planning step 2", ["Asking the model", *STOP]),
    "error": ("Stopped: step 1 is blocked", ["This step never runs.", "Stopped", *STOP]),
    "confirm": ("Step 1 waits for your yes",
                ["Answer in the terminal",
                 "Cmd Tab Go to the terminal y Return Run this step n Return Stop the run "
                 "Esc Esc Take back control"]),
    "done": ("Done: 0 steps ran", STOP),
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


@pytest.mark.parametrize("state, mode, number, title", [
    ("main", Mode.DRY_RUN, 3, "Plan ready: 3 steps"),
    ("main", Mode.LIVE, 2, "Step 2 runs"),
    ("empty", Mode.DRY_RUN, 1, "Waiting for a task"),
    ("busy", Mode.DRY_RUN, 2, "Planning step 2"),
    ("confirm", Mode.LIVE, 3, "Step 3 waits for your yes"),
])
def test_titles_match_the_design(state, mode, number, title):
    assert card.title_for(state, mode, number) == title


def test_key_copy_matches_the_design():
    assert list(card.KEY_TEXT.values()) == [
        "Safe: low risk", "Review: always waits for your yes", "Blocked: never runs"]


def test_confirm_card_draws_keycaps_and_a_live_chip(monkeypatch):
    caps = []
    real = card._box

    def spy(base, box, radius, fill, line=None, width=1, bottom=None):
        if bottom == 2:      # only a keycap has a thicker bottom border
            caps.append(box)
        return real(base, box, radius, fill, line, width, bottom)

    monkeypatch.setattr(card, "_box", spy)
    texts = spy_text(monkeypatch)
    render_marks(make_frame(), [dec(target=Point(100, 350), risk=Risk.REVIEW)],
                 state="confirm", mode=Mode.LIVE)
    assert [round(box[3] - box[1]) for box in caps] == [33] * 8  # Cmd Tab, y Return, n Return, Esc Esc
    assert "Live" in texts and "Dry run" not in texts


@pytest.mark.parametrize("sample", [True, False])
def test_sample_pill_is_only_in_sample_frames(monkeypatch, sample, tmp_path):
    texts = spy_text(monkeypatch)
    render_marks(make_frame(), [], sample=sample)
    ImageOverlay(tmp_path, sample=sample).show(make_frame(), [dec(target=Point(100, 350))])
    assert texts.count(card.SAMPLE_TEXT) == (2 if sample else 0)


def test_live_layer_never_draws_the_sample_pill(monkeypatch):
    texts = spy_text(monkeypatch)
    live_layer(make_frame(), [], (W, H))
    assert card.SAMPLE_TEXT not in texts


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
    assert "Planning step 2" in texts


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
    for line in ["Nothing was clicked", "The model key is missing:", "ANTHROPIC_API_KEY",
                 "--model ollama:llava", "Check the setup with", "updraft doctor"]:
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
    assert texts.count("2") == 2 and texts.count("1") == 1    # step 1: in the list, no ring


@pytest.mark.parametrize("mode, checks", [(Mode.DRY_RUN, 0), (Mode.LIVE, 1)])
def test_only_a_live_run_checks_the_earlier_steps(monkeypatch, mode, checks):
    icons = []
    real = card._icon

    def spy(base, name, *args, **kwargs):
        icons.append(name)
        return real(base, name, *args, **kwargs)

    monkeypatch.setattr(card, "_icon", spy)
    texts = spy_text(monkeypatch)
    render_marks(make_frame(), [dec(), dec()], mode=mode, done=1)
    assert icons.count("check") == checks
    assert texts.count("safe") == 2 - checks      # each step without a check has its status word


def test_image_overlay_title_says_ready_only_at_the_end(tmp_path, monkeypatch):
    ov = ImageOverlay(tmp_path)
    texts = spy_text(monkeypatch)
    ov.show(make_frame(), [dec(target=Point(100, 350))])
    assert "Planning step 1" in texts and "Plan ready: 1 step" not in texts
    ov.show(make_frame(), [dec(kind=ActionKind.DONE, label="")])
    assert "Plan ready: 1 step" in texts


def test_a_long_error_keeps_the_card_on_the_screen(monkeypatch):
    texts = spy_text(monkeypatch)
    error = 'Provider error 400: {"message": "' + "bad request\n\n" * 70 + '"}'
    out = render_marks(make_frame((1440, 900)), [], state="error", error=error)
    x, _ = card_origin(1440)
    assert close(out.getpixel((x + 10, 890)), PLAIN)      # the card ends above the screen edge
    lines = [text for text in texts if "bad" in text or "request" in text]
    assert len(lines) <= card.MAX_ERROR_LINES and lines[-1].endswith("…")


def test_line_breaks_in_the_task_and_the_reason_do_not_fail(monkeypatch):
    texts = spy_text(monkeypatch)
    d = SafetyDecision(Action(ActionKind.CLICK, Point(100, 350)), Risk.REVIEW, "One\n\n\ntwo.")
    render_marks(make_frame(), [d], task="Do these\nthings\n\nnow\n\n\n")
    assert "Task: Do these things now" in texts and "One two." in texts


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
    assert close(out.getpixel((x + 10, y + 60)), PLAIN)        # the card left the top right
    assert close(out.getpixel((50, y + 60)), DARK.surface, 6)  # and went to the top left
    assert close(out.getpixel((760 + 38, 300)), DARK.safe)


def test_a_ring_that_fills_the_screen_is_painted_over_the_card_and_the_key():
    out = render_marks(make_frame(), [dec(box=(20, 200, W - 250, H - 260))])
    assert close(out.getpixel((600, 192)), DARK.safe)          # inside the card area
    assert close(out.getpixel((100, H - 52)), DARK.safe)       # inside the key area
