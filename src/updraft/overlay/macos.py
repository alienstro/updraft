"""Live overlay on macOS: a click-through transparent window with the marks.

Every pyobjc import is inside a function, so importing this file works on Linux.
"""

from __future__ import annotations

import io
import sys
import threading
from typing import Sequence

from PIL import Image

from updraft.overlay.image import step_view
from updraft.overlay.render import draw_overlay
from updraft.types import ActionKind, ConfirmPolicy, Frame, Mode, Risk, SafetyDecision


def live_layer(frame: Frame, decisions: Sequence[SafetyDecision],
               screen_size: tuple[float, float], theme: str = "dark", *, task: str = "",
               state: str = "main", done: int = 0, error: str = "") -> Image.Image:
    """The transparent overlay at frame resolution, with sizes in screen points."""
    layer = Image.new("RGBA", (frame.width, frame.height), (0, 0, 0, 0))
    scale = frame.width / screen_size[0] if screen_size[0] else 1.0
    draw_overlay(layer, decisions, theme, mode=Mode.LIVE, task=task, state=state, done=done,
                 scale=scale, error=error)
    return layer


# MAC-LIVE: checked by hand on a Mac
class MacOverlay:
    """Borderless, transparent, click-through window at the screen-saver level.

    Threading: the CLI calls show() and clear() from the agent loop on the main thread,
    where no Cocoa run loop is running. On first use this class starts NSApplication
    with the accessory activation policy (no Dock icon). show() and clear() draw on the
    calling thread and then pump the run loop for about 0.05 s so the window paints.
    Called from any other thread, they raise RuntimeError.

    Targets are pixels of the captured frame. The window draws one image of the frame
    size over the whole screen, so the image scales to points by itself.
    """

    PUMP_SECONDS = 0.05
    HOLD_SECONDS = 3.0

    def __init__(self, theme: str = "dark", task: str = "",
                 confirm_policy: ConfirmPolicy = ConfirmPolicy.EACH):
        self.theme = theme
        self.task = task
        self.confirm_policy = confirm_policy
        self._history: list[SafetyDecision] = []
        self._ran = 0                  # steps that ran for certain
        self._frame_size = (0, 0)      # pixels of the last frame, or of the screen
        self._window = None
        self._view = None
        self._app = None
        self._screen_size = (0.0, 0.0)

    def _check_thread(self) -> None:
        if threading.current_thread() is not threading.main_thread():
            raise RuntimeError("The live overlay must be used from the main thread.")

    def _pump(self, seconds: float = PUMP_SECONDS) -> None:
        import Foundation  # type: ignore

        if self._view is not None:
            self._view.display()
        Foundation.NSRunLoop.currentRunLoop().runUntilDate_(
            Foundation.NSDate.dateWithTimeIntervalSinceNow_(seconds))

    def _ensure_window(self):
        if self._window is not None:
            return
        import AppKit  # type: ignore

        self._app = AppKit.NSApplication.sharedApplication()
        self._app.setActivationPolicy_(AppKit.NSApplicationActivationPolicyAccessory)

        screen = AppKit.NSScreen.mainScreen()
        frame = screen.frame()

        class _MarksView(AppKit.NSView):
            image = None   # NSImage of the whole overlay

            def isFlipped(self):
                return True

            def drawRect_(self, rect):
                if self.image is not None:
                    self.image.drawInRect_fromRect_operation_fraction_respectFlipped_hints_(
                        self.bounds(), AppKit.NSZeroRect,
                        AppKit.NSCompositingOperationSourceOver, 1.0, True, None)

        window = AppKit.NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
            frame, AppKit.NSWindowStyleMaskBorderless, AppKit.NSBackingStoreBuffered, False)
        window.setOpaque_(False)
        window.setBackgroundColor_(AppKit.NSColor.clearColor())
        window.setIgnoresMouseEvents_(True)
        window.setLevel_(AppKit.NSScreenSaverWindowLevel)
        window.setHasShadow_(False)
        # Screen capture skips this window, so the model does not see the overlay.
        window.setSharingType_(AppKit.NSWindowSharingNone)
        view = _MarksView.alloc().initWithFrame_(frame)
        window.setContentView_(view)
        self._window, self._view = window, view
        self._screen_size = (frame.size.width, frame.size.height)
        factor = float(screen.backingScaleFactor())
        self._frame_size = (round(frame.size.width * factor), round(frame.size.height * factor))

    def show(self, frame: Frame, decisions: Sequence[SafetyDecision]) -> None:
        self._check_thread()
        self._ensure_window()
        self._frame_size = (frame.width, frame.height)

        steps, state = step_view(decisions)
        done = len(self._history)
        # The agent stops when the user says no, so each earlier step did run.
        self._history.extend(steps)
        if any(d.action.kind == ActionKind.DONE for d in decisions):
            state = "done"
        elif state != "error" and steps and (self.confirm_policy == ConfirmPolicy.EACH
                                           or steps[-1].risk == Risk.REVIEW):
            state = "confirm"
        self._draw(self._history, state, done)

    def waiting(self) -> None:
        """The card before the task starts."""
        self._check_thread()
        self._ensure_window()
        self._draw([], "empty", 0)

    def busy(self) -> None:
        """Every shown step ran. Clear its ring while the model plans the next step."""
        self._check_thread()
        self._ensure_window()
        self._ran = len(self._history)
        self._draw(self._history, "busy", self._ran)

    def fail(self, message: str) -> None:
        """The error card of a failed run. A step that did not finish keeps its ring."""
        self._check_thread()
        self._ensure_window()
        self._draw(self._history, "error", self._ran, message)

    def hold(self) -> None:
        """Keep the last card on screen for HOLD_SECONDS."""
        self._check_thread()
        if self._window is not None:
            self._pump(self.HOLD_SECONDS)

    def _draw(self, decisions: Sequence[SafetyDecision], state: str, done: int,
              error: str = "") -> None:
        import AppKit  # type: ignore
        import Foundation  # type: ignore

        frame = Frame(*self._frame_size, b"")    # live_layer reads only the size
        layer = live_layer(frame, decisions, self._screen_size, self.theme,
                           task=self.task, state=state, done=done, error=error)
        png = io.BytesIO()
        layer.save(png, format="PNG", compress_level=1)
        data = png.getvalue()
        self._view.image = AppKit.NSImage.alloc().initWithData_(
            Foundation.NSData.dataWithBytes_length_(data, len(data)))
        self._view.setNeedsDisplay_(True)
        self._window.orderFrontRegardless()
        self._pump()

    def clear(self) -> None:
        self._check_thread()
        if self._window is None:
            return
        self._view.image = None
        self._window.orderOut_(None)
        self._pump()


# MAC-LIVE: checked by hand on a Mac
def make_live_overlay(task: str = "",
                      confirm_policy: ConfirmPolicy = ConfirmPolicy.EACH) -> MacOverlay:
    if sys.platform != "darwin":
        raise RuntimeError("The live overlay needs macOS. Use ImageOverlay on other systems.")
    return MacOverlay(task=task, confirm_policy=confirm_policy)
