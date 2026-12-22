"""Canvas-drawn widgets: plain 3D push keys that sink when pressed, and a segmented speed picker."""

from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont

from src.gui.animation import Tween, blend_color, ease_out

FACE = "#ffffff"
FACE_HOVER = "#f0f4f8"
FACE_DOWN = "#e1e8ef"
EDGE = "#aab6c2"
BORDER = "#c3ccd5"
LATCH_FACE = "#fbe4e4"
LATCH_EDGE = "#c98686"
KEY_INK = "#3e4c59"
TITLE_INK = "#1f2933"
HINT_INK = "#52606d"
DISABLED_FACE = "#f1f3f5"
DISABLED_EDGE = "#d5dbe1"
DISABLED_INK = "#8a96a3"
SELECTED_FACE = "#3e4c59"
SELECTED_EDGE = "#1f2933"
DEPTH = 4
PRESS_FLASH_MS = 130


PREFERRED_FONTS = ("Aptos", "Segoe UI")
_ui_family = "Segoe UI"
_semibold_family: str | None = None
_mono_family = "Consolas"


def choose_ui_font(root: tk.Misc) -> str:
    """Use Aptos when it is installed, otherwise the next available preferred family; nothing is ever installed."""
    global _ui_family, _semibold_family, _mono_family
    installed = set(tkfont.families(root))
    _mono_family = "Aptos Mono" if "Aptos Mono" in installed else "Consolas"
    for family in PREFERRED_FONTS:
        if family in installed:
            _ui_family = family
            semibold = f"{family} SemiBold" if family == "Aptos" else f"{family} Semibold"
            _semibold_family = semibold if semibold in installed else None
            return family
    _ui_family = "TkDefaultFont"
    return _ui_family


def ui_font(size: int, weight: str = "normal") -> tuple[str, int, str]:
    """`weight` is normal, semibold (headings, titles) or bold (the few key values)."""
    if weight == "semibold":
        if _semibold_family is not None:
            return _semibold_family, size, "normal"
        return _ui_family, size, "bold"
    return _ui_family, size, weight


def mono_font(size: int, weight: str = "normal") -> tuple[str, int, str]:
    return _mono_family, size, weight


def rounded_rect_points(x1: float, y1: float, x2: float, y2: float, r: float) -> tuple[float, ...]:
    """Corner points for `create_polygon(..., smooth=True)` that draw a rounded rectangle."""
    return (
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    )


def soft_rounded_rect(canvas: tk.Canvas, box: tuple[float, float, float, float], radius: float, fill: str,
                      background: str, outline: str = "", width: float = 1, tags: tuple[str, ...] = ()) -> int:
    """Rounded rectangle with a 1 px halo blended into the background, which hides the canvas's jagged edges."""
    x1, y1, x2, y2 = box
    edge = outline or fill
    canvas.create_polygon(rounded_rect_points(x1 - 1, y1 - 1, x2 + 1, y2 + 1, radius + 1), smooth=True,
                          splinesteps=24, fill=blend_color(edge, background, 0.6), outline="", tags=tags)
    return canvas.create_polygon(rounded_rect_points(x1, y1, x2, y2, radius), smooth=True, splinesteps=24,
                                 fill=fill, outline=outline, width=width, tags=tags)


class PushButton(tk.Canvas):
    """Raised key-style button: it sinks while pressed, and a latched button stays down (an ON switch)."""

    def __init__(
        self,
        parent: tk.Misc,
        key: str,
        title: str,
        hint: str,
        command,
        background: str,
        on_hover=None,
        width: int = 272,
        height: int = 42,
    ) -> None:
        super().__init__(
            parent, width=width, height=height, background=background,
            highlightthickness=0, borderwidth=0, cursor="hand2",
        )
        self.key, self.title, self.hint = key, title, hint
        self.command = command
        self.on_hover = on_hover
        self.enabled = True
        self.latched = False
        self._hover_mix = 0.0
        self._sink = 0.0
        self._pressed = False
        self._hover_tween = Tween(self)
        self._sink_tween = Tween(self)
        self._release_job: str | None = None
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<ButtonRelease-1>", self._release)
        self._draw()

    def set_enabled(self, enabled: bool) -> None:
        if enabled == self.enabled:
            return
        self.enabled = enabled
        self.configure(cursor="hand2" if enabled else "arrow")
        self._draw()

    def set_latched(self, latched: bool) -> None:
        if latched == self.latched:
            return
        self.latched = latched
        self._sink_to(1.0 if latched else 0.0)

    def invoke(self) -> None:
        if self.enabled:
            self.command()

    def flash(self) -> None:
        """Show a quick press and release, used when the keyboard shortcut triggers the button."""
        if not self.enabled:
            return
        self._sink_to(1.0, 60)
        if self._release_job is not None:
            self.after_cancel(self._release_job)
        self._release_job = self.after(PRESS_FLASH_MS, self._end_flash)

    def cancel_animations(self) -> None:
        self._hover_tween.cancel()
        self._sink_tween.cancel()
        if self._release_job is not None:
            self.after_cancel(self._release_job)
            self._release_job = None

    def _end_flash(self) -> None:
        self._release_job = None
        if not self._pressed:
            self._sink_to(1.0 if self.latched else 0.0)

    def _hover_to(self, target: float) -> None:
        start = self._hover_mix

        def frame(t: float) -> None:
            self._hover_mix = start + (target - start) * ease_out(t)
            self._draw()

        self._hover_tween.start(140, frame)

    def _sink_to(self, target: float, duration_ms: int = 80) -> None:
        start = self._sink

        def frame(t: float) -> None:
            self._sink = start + (target - start) * ease_out(t)
            self._draw()

        self._sink_tween.start(duration_ms, frame)

    def _enter(self, _event) -> None:
        if self.on_hover is not None:
            self.on_hover(f"{self.key}. {self.title} - {self.hint}")
        if self.enabled:
            self._hover_to(1.0)

    def _leave(self, _event) -> None:
        if self._pressed:
            self._pressed = False
            self._sink_to(1.0 if self.latched else 0.0)
        self._hover_to(0.0)

    def _press(self, _event) -> None:
        if self.enabled:
            self._pressed = True
            self._sink_to(1.0, 50)

    def _release(self, event) -> None:
        was_pressed = self._pressed
        self._pressed = False
        inside = 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height()
        if was_pressed and inside:
            self.invoke()
        self._sink_to(1.0 if self.latched else 0.0)

    def _draw(self) -> None:
        self.delete("all")
        width, height = int(self["width"]), int(self["height"])
        sink = round((DEPTH - 1) * self._sink)
        if not self.enabled:
            face, edge, key_ink, title_ink, hint_ink = (
                DISABLED_FACE, DISABLED_EDGE, DISABLED_INK, DISABLED_INK, DISABLED_INK,
            )
        else:
            face = blend_color(FACE, FACE_HOVER, self._hover_mix)
            face = blend_color(face, FACE_DOWN, self._sink)
            edge, key_ink, title_ink, hint_ink = EDGE, KEY_INK, TITLE_INK, HINT_INK
            if self.latched:
                face, edge = LATCH_FACE, LATCH_EDGE

        background = self["background"]
        soft_rounded_rect(self, (2, DEPTH + 1, width - 2, height - 2), 7, edge, background)
        top, bottom = 2 + sink, height - DEPTH - 1 + sink
        soft_rounded_rect(self, (2, top, width - 2, bottom), 7, face, edge, outline=edge if self.latched else BORDER)
        middle = (top + bottom) / 2
        self.create_text(20, middle, text=self.key, fill=key_ink, font=ui_font(12, "semibold"))
        self.create_line(36, top + 7, 36, bottom - 7, fill=BORDER)
        self.create_text(46, middle - 9, text=self.title, anchor="w", fill=title_ink, font=ui_font(10, "semibold"))
        self.create_text(46, middle + 9, text=self.hint, anchor="w", fill=hint_ink, font=ui_font(9))


class SegmentedControl(tk.Canvas):
    """Row of small push keys where exactly one stays pressed (used for the animation speed)."""

    def __init__(self, parent: tk.Misc, options: tuple[str, ...], selected: str, on_change,
                 background: str, width: int = 272, height: int = 30) -> None:
        super().__init__(parent, width=width, height=height, background=background, highlightthickness=0)
        self.options = options
        self.selected = selected
        self.on_change = on_change
        self.bind("<ButtonRelease-1>", self._click)
        self.configure(cursor="hand2")
        self._draw()

    def select(self, option: str) -> None:
        if option not in self.options:
            raise ValueError(f"Unknown option {option!r}.")
        self.selected = option
        self._draw()
        self.on_change(option)

    def _click(self, event) -> None:
        segment = int(self["width"]) / len(self.options)
        index = min(int(event.x // segment), len(self.options) - 1)
        self.select(self.options[index])

    def _draw(self) -> None:
        self.delete("all")
        width, height = int(self["width"]), int(self["height"])
        segment = width / len(self.options)
        depth = DEPTH
        for index, option in enumerate(self.options):
            x1, x2 = index * segment + 2, (index + 1) * segment - 2
            down = option == self.selected
            sink = depth - 1 if down else 0
            edge = SELECTED_EDGE if down else EDGE
            soft_rounded_rect(self, (x1 + 1, depth + 1, x2 - 1, height - 2), 6, edge, self["background"])
            soft_rounded_rect(self, (x1 + 1, 2 + sink, x2 - 1, height - depth - 1 + sink), 6,
                              SELECTED_FACE if down else FACE, edge, outline=SELECTED_EDGE if down else BORDER)
            self.create_text(
                (x1 + x2) / 2, (height - depth) / 2 + sink + 1, text=option,
                fill="#ffffff" if down else TITLE_INK, font=ui_font(9, "semibold" if down else "normal"),
            )
