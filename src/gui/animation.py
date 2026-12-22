"""Easing curves and a frame-based tween runner on top of tkinter's `after` timer."""

from __future__ import annotations

import math
import time

# Painting ~100 canvas circles costs ~20 ms on a typical laptop, so 30 fps keeps every frame on time
FRAME_MS = 33


def clamp01(value: float) -> float:
    return 0.0 if value < 0 else 1.0 if value > 1 else value


def lerp(start: float, end: float, t: float) -> float:
    return start + (end - start) * t


def ease_in_out(t: float) -> float:
    t = clamp01(t)
    return 0.5 - math.cos(math.pi * t) / 2


def ease_out(t: float) -> float:
    t = clamp01(t)
    return 1 - (1 - t) * (1 - t) * (1 - t)


def ease_out_back(t: float) -> float:
    """Overshoots slightly past 1 before settling, for a soft 'pop'."""
    t = clamp01(t)
    overshoot = 1.70158
    shifted = t - 1
    return 1 + (overshoot + 1) * shifted * shifted * shifted + overshoot * shifted * shifted


def blend_color(start: str, end: str, t: float) -> str:
    """Mix two '#rrggbb' colours; t = 0 gives `start`, t = 1 gives `end`."""
    t = clamp01(t)
    channels = (
        round(lerp(int(start[index:index + 2], 16), int(end[index:index + 2], 16), t))
        for index in (1, 3, 5)
    )
    return "#" + "".join(f"{channel:02x}" for channel in channels)


class Tween:
    """Runs `on_frame(progress)` for `duration_ms`, then `on_done()`; `finish()` jumps to the end."""

    def __init__(self, root) -> None:
        self.root = root
        self._job: str | None = None
        self._on_frame = None
        self._on_done = None
        self._started = 0.0
        self._duration = 1

    def is_running(self) -> bool:
        return self._on_frame is not None

    def start(self, duration_ms: int, on_frame, on_done=None) -> None:
        self.finish()
        self._on_frame = on_frame
        self._on_done = on_done
        self._started = time.monotonic()
        self._duration = max(int(duration_ms), 1)
        if duration_ms <= 0:
            self.finish()
            return
        on_frame(0.0)
        self._job = self.root.after(FRAME_MS, self._tick)

    def _tick(self) -> None:
        self._job = None
        # Progress follows the clock, so a slow frame never stretches the animation
        progress = (time.monotonic() - self._started) * 1000 / self._duration
        if progress >= 1:
            self.finish()
            return
        self._on_frame(progress)
        self._job = self.root.after(FRAME_MS, self._tick)

    def finish(self) -> None:
        """Draw the final frame and run the completion callback right away."""
        if self._job is not None:
            self.root.after_cancel(self._job)
            self._job = None
        on_frame, on_done = self._on_frame, self._on_done
        self._on_frame = None
        self._on_done = None
        if on_frame is not None:
            on_frame(1.0)
        if on_done is not None:
            on_done()

    def cancel(self) -> None:
        if self._job is not None:
            self.root.after_cancel(self._job)
            self._job = None
        self._on_frame = None
        self._on_done = None
