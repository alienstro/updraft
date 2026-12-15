"""Live overlay on macOS: a click-through transparent window with the marks.

Every pyobjc import is inside a function, so importing this file works on Linux.
"""

from __future__ import annotations

import sys
import threading
from typing import Sequence

from updraft.overlay.layout import (BADGE_OFFSET, BADGE_RADIUS, FONT_SIZE, PILL_PAD_X,
                                    RING_RADIUS, RING_WIDTH, corner_layout, pill_box,
                                    to_screen_points)
from updraft.overlay.render import mark_text
from updraft.overlay.style import palette_for
from updraft.types import Frame, SafetyDecision


# MAC-LIVE: checked by hand on a Mac
class MacOverlay:
    """Borderless, transparent, click-through window at the screen-saver level.

    Threading: the CLI calls show() and clear() from the agent loop on the main thread,
    where no Cocoa run loop is running. On first use this class starts NSApplication
    with the accessory activation policy (no Dock icon). show() and clear() draw on the
    calling thread and then pump the run loop for about 0.05 s so the window paints.
    Called from any other thread, they raise RuntimeError.

    Targets are pixels of the captured frame; the window uses points, so each target
    is scaled by screen size in points / frame size in pixels.
    """

    PUMP_SECONDS = 0.05

    def __init__(self, theme: str = "dark"):
        self.theme = theme
        self._window = None
        self._view = None
        self._app = None
        self._screen_size = (0.0, 0.0)

    def _check_thread(self) -> None:
        if threading.current_thread() is not threading.main_thread():
            raise RuntimeError("The live overlay must be used from the main thread.")

    def _pump(self) -> None:
        import Foundation  # type: ignore

        if self._view is not None:
            self._view.display()
        Foundation.NSRunLoop.currentRunLoop().runUntilDate_(
            Foundation.NSDate.dateWithTimeIntervalSinceNow_(self.PUMP_SECONDS))

    def _ensure_window(self):
        if self._window is not None:
            return
        import AppKit  # type: ignore

        self._app = AppKit.NSApplication.sharedApplication()
        self._app.setActivationPolicy_(AppKit.NSApplicationActivationPolicyAccessory)

        pal = palette_for(self.theme)
        frame = AppKit.NSScreen.mainScreen().frame()

        def color(rgb, alpha=1.0):
            return AppKit.NSColor.colorWithSRGBRed_green_blue_alpha_(
                rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, alpha)

        def attrs(rgb, size):
            return {
                AppKit.NSFontAttributeName: AppKit.NSFont.systemFontOfSize_(size),
                AppKit.NSForegroundColorAttributeName: color(rgb),
            }

        def text_size(text, size):
            s = AppKit.NSString.stringWithString_(text).sizeWithAttributes_(
                attrs(pal.pill_text, size))
            return (int(s.width + 0.999), int(s.height + 0.999))

        def draw_text(text, x, cy, rgb, size):
            h = text_size(text, size)[1]
            AppKit.NSString.stringWithString_(text).drawAtPoint_withAttributes_(
                AppKit.NSMakePoint(x, cy - h / 2), attrs(rgb, size))

        def draw_pill(box, text, rgb):
            x0, y0, x1, y1 = box
            radius = (y1 - y0) / 2
            path = AppKit.NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(
                AppKit.NSMakeRect(x0, y0, x1 - x0, y1 - y0), radius, radius)
            color(pal.pill_fill).setFill()
            path.fill()
            path.setLineWidth_(2)
            color(rgb).setStroke()
            path.stroke()
            draw_text(text, x0 + PILL_PAD_X, (y0 + y1) / 2, pal.pill_text, FONT_SIZE)

        def oval(cx, cy, r):
            return AppKit.NSBezierPath.bezierPathWithOvalInRect_(
                AppKit.NSMakeRect(cx - r, cy - r, 2 * r, 2 * r))

        def draw_ring(x, y, rgb, number):
            halo = oval(x, y, RING_RADIUS)
            halo.setLineWidth_(12)
            color(rgb, 0.25).setStroke()
            halo.stroke()
            ring = oval(x, y, RING_RADIUS)
            ring.setLineWidth_(RING_WIDTH)
            color(rgb).setStroke()
            ring.stroke()
            bx, by = x - BADGE_OFFSET, y - BADGE_OFFSET
            badge = oval(bx, by, BADGE_RADIUS)
            color(rgb).setFill()
            badge.fill()
            badge.setLineWidth_(1)
            color(pal.pill_fill).setStroke()
            badge.stroke()
            label = str(number)
            tw, th = text_size(label, 13)
            AppKit.NSString.stringWithString_(label).drawAtPoint_withAttributes_(
                AppKit.NSMakePoint(bx - tw / 2, by - th / 2), attrs(pal.badge_text, 13))

        class _MarksView(AppKit.NSView):
            rings = []   # (x, y, rgb, number), in points
            pills = []   # (text, anchor or None, rgb)

            def isFlipped(self):
                return True

            def drawRect_(self, rect):
                b = self.bounds()
                size = (int(b.size.width), int(b.size.height))
                for x, y, rgb, number in self.rings:
                    draw_ring(x, y, rgb, number)
                corner = []
                for text, anchor, rgb in self.pills:
                    if anchor is None:
                        corner.append((text, rgb))
                    else:
                        draw_pill(pill_box(size, anchor, text_size(text, FONT_SIZE)),
                                  text, rgb)
                if corner:
                    boxes, more_box, hidden = corner_layout(
                        size, [text_size(t, FONT_SIZE) for t, _ in corner],
                        text_size("+99 more", FONT_SIZE))
                    for box, (text, rgb) in zip(boxes, corner):
                        draw_pill(box, text, rgb)
                    if more_box is not None:
                        draw_pill(more_box, f"+{hidden} more", pal.pill_text)

        window = AppKit.NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
            frame, AppKit.NSWindowStyleMaskBorderless, AppKit.NSBackingStoreBuffered, False)
        window.setOpaque_(False)
        window.setBackgroundColor_(AppKit.NSColor.clearColor())
        window.setIgnoresMouseEvents_(True)
        window.setLevel_(AppKit.NSScreenSaverWindowLevel)
        window.setHasShadow_(False)
        view = _MarksView.alloc().initWithFrame_(frame)
        window.setContentView_(view)
        self._window, self._view = window, view
        self._screen_size = (frame.size.width, frame.size.height)

    def show(self, frame: Frame, decisions: Sequence[SafetyDecision]) -> None:
        self._check_thread()
        self._ensure_window()
        pal = palette_for(self.theme)
        rings, pills = [], []
        for i, d in enumerate(decisions, start=1):
            t = d.action.target
            rgb = pal.risk_color(d.risk)
            anchor = None
            if t is not None:
                x, y = to_screen_points(t.x, t.y, (frame.width, frame.height),
                                        self._screen_size)
                rings.append((x, y, rgb, i))
                anchor = (round(x), round(y))
            pills.append((mark_text(i, d), anchor, rgb))
        self._view.rings = rings
        self._view.pills = pills
        self._view.setNeedsDisplay_(True)
        self._window.orderFrontRegardless()
        self._pump()

    def clear(self) -> None:
        self._check_thread()
        if self._window is None:
            return
        self._view.rings = []
        self._view.pills = []
        self._window.orderOut_(None)
        self._pump()


# MAC-LIVE: checked by hand on a Mac
def make_live_overlay() -> MacOverlay:
    if sys.platform != "darwin":
        raise RuntimeError("The live overlay needs macOS. Use ImageOverlay on other systems.")
    return MacOverlay()
