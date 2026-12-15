"""Shared helpers to move between Pillow images and Frame. Part of the fixed contract."""

from __future__ import annotations

import io
import time

from PIL import Image

from updraft.types import Frame


def frame_from_image(img: Image.Image, timestamp: float | None = None) -> Frame:
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="PNG")
    return Frame(
        width=img.width,
        height=img.height,
        png=buf.getvalue(),
        timestamp=time.time() if timestamp is None else timestamp,
    )


def image_from_frame(frame: Frame) -> Image.Image:
    img = Image.open(io.BytesIO(frame.png))
    img.load()
    return img.convert("RGB")
