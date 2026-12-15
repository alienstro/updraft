"""Live macOS backend. Every pyobjc import is inside a function so Linux can import this file."""

from __future__ import annotations

import io
import re
import subprocess
import threading
import time

from updraft.act.keys import KEY_CODES, MODIFIER_KEYS
from updraft.act.killswitch import DoubleTapDetector
from updraft.act.takeover import TakeoverDetector
from updraft.types import Action, ActionKind, Frame, PermissionStatus

SYNTHETIC_TAG = 0x55504452  # "UPDR", stored in kCGEventSourceUserData on our own events
APP_NAME_RE = re.compile(r"^[A-Za-z0-9 ._][A-Za-z0-9 ._-]{0,63}$")
MAX_WAIT_S = 5.0
_KEYCODE_TO_NAME = {v: k for k, v in KEY_CODES.items()}


def _quartz():
    import Quartz  # type: ignore[import-not-found]

    return Quartz


# MAC-LIVE: checked by hand on a Mac
class MacScreen:
    """Captures the main display, scaled to points, as a PNG Frame."""

    def capture(self) -> Frame:
        from PIL import Image

        Q = _quartz()
        bounds = Q.CGDisplayBounds(Q.CGMainDisplayID())
        w, h = int(bounds.size.width), int(bounds.size.height)
        image = Q.CGWindowListCreateImage(
            bounds, Q.kCGWindowListOptionOnScreenOnly,
            Q.kCGNullWindowID, Q.kCGWindowImageDefault)
        if image is None:
            raise RuntimeError("Screen capture failed. Allow Screen Recording in System Settings.")
        pw, ph = Q.CGImageGetWidth(image), Q.CGImageGetHeight(image)
        bpr = Q.CGImageGetBytesPerRow(image)
        data = bytes(Q.CGDataProviderCopyData(Q.CGImageGetDataProvider(image)))
        img = Image.frombuffer("RGBA", (pw, ph), data, "raw", "BGRA", bpr, 1).convert("RGB")
        if (pw, ph) != (w, h):
            img = img.resize((w, h), Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return Frame(width=w, height=h, png=buf.getvalue(), timestamp=time.time())


# MAC-LIVE: checked by hand on a Mac
class MacActuator:
    """Sends mouse and key events. Each event carries SYNTHETIC_TAG."""

    def perform(self, action: Action) -> None:
        k = action.kind
        if k is ActionKind.CLICK:
            self._click(action, 1)
        elif k is ActionKind.DOUBLE_CLICK:
            self._click(action, 2)
        elif k is ActionKind.TYPE:
            self._type(action.text or "")
        elif k is ActionKind.KEY:
            self._key(action.keys)
        elif k is ActionKind.SCROLL:
            self._scroll(action)
        elif k is ActionKind.OPEN_APP:
            self._open_app(action.text or "")
        elif k is ActionKind.WAIT:
            time.sleep(min(max(action.amount, 0) / 1000.0, MAX_WAIT_S))
        elif k is ActionKind.DONE:
            return
        else:
            raise ValueError(f"Unsupported action: {k}")

    def _post(self, event) -> None:
        Q = _quartz()
        Q.CGEventSetIntegerValueField(event, Q.kCGEventSourceUserData, SYNTHETIC_TAG)
        Q.CGEventPost(Q.kCGHIDEventTap, event)

    def _point(self, action: Action):
        if action.target is None:
            raise ValueError("This action needs a target point.")
        return (float(action.target.x), float(action.target.y))

    def _click(self, action: Action, count: int) -> None:
        Q = _quartz()
        pt = self._point(action)
        self._post(Q.CGEventCreateMouseEvent(None, Q.kCGEventMouseMoved, pt, Q.kCGMouseButtonLeft))
        for n in range(1, count + 1):
            for etype in (Q.kCGEventLeftMouseDown, Q.kCGEventLeftMouseUp):
                ev = Q.CGEventCreateMouseEvent(None, etype, pt, Q.kCGMouseButtonLeft)
                Q.CGEventSetIntegerValueField(ev, Q.kCGMouseEventClickState, n)
                self._post(ev)

    def _scroll(self, action: Action) -> None:
        Q = _quartz()
        pt = self._point(action)
        self._post(Q.CGEventCreateMouseEvent(None, Q.kCGEventMouseMoved, pt, Q.kCGMouseButtonLeft))
        # Negative amount is up; the CGEvent wheel is positive for up.
        self._post(Q.CGEventCreateScrollWheelEvent(None, Q.kCGScrollEventUnitLine, 1, -action.amount))

    def _type(self, text: str) -> None:
        Q = _quartz()
        for ch in text:
            for down in (True, False):
                ev = Q.CGEventCreateKeyboardEvent(None, 0, down)
                Q.CGEventKeyboardSetUnicodeString(ev, len(ch.encode("utf-16-le")) // 2, ch)
                self._post(ev)

    def _key(self, keys: tuple[str, ...]) -> None:
        names = [n.lower() for n in keys]
        for n in names:
            if n not in KEY_CODES:
                raise ValueError(f"Unknown key: {n}")
        Q = _quartz()
        mods = [n for n in names if n in MODIFIER_KEYS]
        mains = [n for n in names if n not in MODIFIER_KEYS]
        flag_map = {
            "cmd": Q.kCGEventFlagMaskCommand, "shift": Q.kCGEventFlagMaskShift,
            "option": Q.kCGEventFlagMaskAlternate, "ctrl": Q.kCGEventFlagMaskControl,
            "fn": Q.kCGEventFlagMaskSecondaryFn,
        }
        flags = 0
        for m in mods:
            flags |= flag_map[m]
        for n in (mains or mods[-1:]):
            for down in (True, False):
                ev = Q.CGEventCreateKeyboardEvent(None, KEY_CODES[n], down)
                if mains:
                    Q.CGEventSetFlags(ev, flags)
                self._post(ev)

    def _open_app(self, name: str) -> None:
        if name.startswith("-") or not APP_NAME_RE.fullmatch(name):
            raise ValueError("App name has characters that are not allowed.")
        try:
            subprocess.run(["/usr/bin/open", "-a", name], check=True, timeout=10,
                           capture_output=True)
        except subprocess.CalledProcessError:
            raise ValueError(f"No app named {name!r} could be opened.") from None


def handle_tap_event(etype, types, key_name, location, synthetic, kill, takeover) -> bool:
    """Pure decision logic for the tap callback. Returns True if the tap must be re-enabled.

    `types` has kCGEventKeyDown, kCGEventMouseMoved, kCGEventTapDisabledByTimeout and
    kCGEventTapDisabledByUserInput. `key_name` and `location` are callables, read only when needed.
    """
    if etype in (types.kCGEventTapDisabledByTimeout, types.kCGEventTapDisabledByUserInput):
        return True
    if etype == types.kCGEventKeyDown and not synthetic():
        kill.press(key_name())
    elif etype == types.kCGEventMouseMoved:
        x, y = location()
        takeover.on_mouse(x, y, synthetic())
    return False


# MAC-LIVE: checked by hand on a Mac
class MacInputMonitor:
    """A listen-only event tap on a background thread feeding the two detectors."""

    def __init__(self, window_s: float = 0.5, threshold_px: int = 6):
        self._kill = DoubleTapDetector(window_s=window_s)
        self._takeover = TakeoverDetector(threshold_px=threshold_px)
        self._thread: threading.Thread | None = None
        self._loop = None
        self._ready = threading.Event()
        self.error = ""

    def start(self) -> None:
        if self._thread is not None:
            return
        self._ready.clear()
        self.error = ""
        thread = threading.Thread(target=self._run, daemon=True)
        self._thread = thread
        thread.start()
        if not self._ready.wait(timeout=2.0) or self.error:
            msg = self.error or ("Could not watch the keyboard: grant Accessibility to your "
                                 "terminal in System Settings > Privacy & Security > Accessibility.")
            self.stop()
            raise RuntimeError(msg)

    def stop(self) -> None:
        thread = self._thread
        if self._loop is not None:
            _quartz().CFRunLoopStop(self._loop)
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=2.0)
        self._thread = None
        self._loop = None

    def kill_requested(self) -> bool:
        return self._kill.triggered

    def user_took_control(self) -> bool:
        return self._takeover.triggered

    def _run(self) -> None:
        Q = _quartz()

        tap_ref: list = []

        def callback(proxy, etype, event, refcon):
            def synthetic():
                return Q.CGEventGetIntegerValueField(event, Q.kCGEventSourceUserData) == SYNTHETIC_TAG

            def key_name():
                code = Q.CGEventGetIntegerValueField(event, Q.kCGKeyboardEventKeycode)
                return _KEYCODE_TO_NAME.get(code, f"code{code}")

            def location():
                loc = Q.CGEventGetLocation(event)
                return loc.x, loc.y

            if handle_tap_event(etype, Q, key_name, location, synthetic, self._kill, self._takeover):
                Q.CGEventTapEnable(tap_ref[0], True)
            return event

        mask = (1 << Q.kCGEventKeyDown) | (1 << Q.kCGEventMouseMoved)
        tap = Q.CGEventTapCreate(Q.kCGSessionEventTap, Q.kCGHeadInsertEventTap,
                                 Q.kCGEventTapOptionListenOnly, mask, callback, None)
        if tap is None:
            self.error = ("Could not watch the keyboard: grant Accessibility to your terminal in "
                          "System Settings > Privacy & Security > Accessibility.")
            self._ready.set()
            return
        tap_ref.append(tap)
        source = Q.CFMachPortCreateRunLoopSource(None, tap, 0)
        self._loop = Q.CFRunLoopGetCurrent()
        Q.CFRunLoopAddSource(self._loop, source, Q.kCFRunLoopCommonModes)
        Q.CGEventTapEnable(tap, True)
        self._ready.set()
        Q.CFRunLoopRun()


# MAC-LIVE: checked by hand on a Mac
class MacPermissionProbe:
    def check(self) -> list[PermissionStatus]:
        return [self._screen(), self._accessibility(), self._microphone()]

    def _screen(self) -> PermissionStatus:
        fix = "Open System Settings > Privacy & Security > Screen Recording and turn on your terminal."
        try:
            granted: bool | None = bool(_quartz().CGPreflightScreenCaptureAccess())
        except Exception:
            granted = None
        return PermissionStatus("Screen Recording", granted, fix)

    def _accessibility(self) -> PermissionStatus:
        fix = "Open System Settings > Privacy & Security > Accessibility and turn on your terminal."
        try:
            from ApplicationServices import AXIsProcessTrusted  # type: ignore[import-not-found]

            granted: bool | None = bool(AXIsProcessTrusted())
        except Exception:
            granted = None
        return PermissionStatus("Accessibility", granted, fix)

    def _microphone(self) -> PermissionStatus:
        fix = "Open System Settings > Privacy & Security > Microphone and turn on your terminal."
        try:
            import AVFoundation  # type: ignore[import-not-found]

            status = AVFoundation.AVCaptureDevice.authorizationStatusForMediaType_(
                AVFoundation.AVMediaTypeAudio)
            granted: bool | None = (status == 3) if status != 0 else None
        except Exception:
            granted = None
        return PermissionStatus("Microphone", granted, fix)
