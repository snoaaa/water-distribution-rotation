"""Tkinter window: push-button actions, an animated queue line, a 100-family board, the Stack and the logs."""

from __future__ import annotations

import math
import tkinter as tk
from tkinter import messagebox, ttk

from src.config import (
    FAMILY_MISSED,
    TOTAL_FAMILIES,
    TURN_MISSED,
    TURN_PAUSED_SHORTAGE,
    TURN_RECOVERED,
    TURN_SERVED,
)
from src.gui.animation import Tween, blend_color, clamp01, ease_in_out, ease_out, ease_out_back, lerp
from src.gui.layout import arc_offset, cell_index_at, grid_cell, line_slot
from src.gui.widgets import PushButton, SegmentedControl, choose_ui_font, mono_font, soft_rounded_rect, ui_font
from src.models.borehole import Borehole
from src.models.records import SimulationSummary, TurnRecord
from src.scenarios import run_scenario_normal_cycle, run_scenario_water_shortage
from src.services.family_registry import FamilyRegistry
from src.services.rotation_manager import RotationManager
from src.services.simulation import DistributionSimulation
from src.structures.array import FixedArray

LOG_LIMIT = 250
STACK_ROWS_SHOWN = 3
STACK_ROW_GAP = 42
AMBIENT_MS = 90

PANEL_WIDTH = 560
QUEUE_HEIGHT = 160
LINE_Y = 80
CARD_HALF_W, CARD_HALF_H = 25, 23
FRONT_SHOWN = 6
SLOT_X0, SLOT_STEP = 110, 62
ELLIPSIS_X, REAR_X = 463, 518
TANK_LEFT, TANK_RIGHT, TANK_TOP, TANK_BOTTOM = 16, 70, 52, 112
TANK_X = (TANK_LEFT + TANK_RIGHT) / 2
WATER_FULL, WATER_LOW = 0.82, 0.07

BOARD_HEIGHT = 344
BOARD_COLUMNS = 10
TILE_W, TILE_H = 53, 30
BOARD_X0, BOARD_Y0 = 15, 6

# (turn animation ms, pause between simulated turns ms)
SPEEDS = {"Slow": (900, 450), "Normal": (520, 160), "Fast": (200, 30)}
DEFAULT_SPEED = "Normal"


# Neutral greys everywhere; colour is kept for water, dry/missed warnings and the front/rear markers
PAGE = "#f4f6f8"
CARD = "#ffffff"
INK = "#1f2933"
MUTED = "#52606d"
FAINT = "#8a96a3"
LINE = "#d3dae1"
SECTION = "#3e4c59"
STAT_FILL = "#f4f6f8"
WATER = "#4a9fd8"
WATER_DEEP = "#2b6f9e"
POINTER = "#3e4c59"
FRONT_COLOR = "#2f9e44"
REAR_COLOR = "#d9480f"
DRY_COLOR = "#d64545"
DRY_WATER = "#f3b6b6"
MISSED_FILL = "#fbe1e1"
MISSED_LINE = "#e39b9b"
MISSED_INK = "#b42318"
TILE_LINE = "#d3dae1"
CARD_LINE = "#aab6c2"
LINK_COLOR = "#9aa5b1"
TRACE_SOFT = "#fff3bf"
TRACE_STRONG = "#ffd43b"
FLASH_SERVED = "#4a9fd8"
FLASH_MISSED = "#e5484d"
STACK_TOP_FILL = "#eef1f4"

# Tile colour deepens like a filling bucket: (minimum litres, fill)
LITRE_FILLS = ((80, "#7fb8e3"), (60, "#a3cdee"), (40, "#c5e0f5"), (20, "#e3f0fa"), (0, "#ffffff"))

LOG_COLORS = {
    TURN_SERVED: INK,
    TURN_MISSED: MISSED_INK,
    TURN_PAUSED_SHORTAGE: DRY_COLOR,
    TURN_RECOVERED: INK,
}
OUTCOME_TEXT = {
    TURN_SERVED: "+20 L, to rear",
    TURN_MISSED: "absent, to Stack",
    TURN_PAUSED_SHORTAGE: "paused (dry)",
    TURN_RECOVERED: "re-enqueued at rear",
}
STATUS_COLORS = {"info": "#8a96a3", "good": "#2f9e44", "warn": "#d9480f", "error": "#d64545"}
TABLE_FORMAT = "{:<8} {:<7} {:>6}  {:<5} {}"


def litre_fill(liters: int) -> str:
    for minimum, fill in LITRE_FILLS:
        if liters >= minimum:
            return fill
    return LITRE_FILLS[-1][1]


def short_id(family_id: object) -> str:
    return str(family_id).replace("FAM-", "")


class RotationWindow:
    """Desktop front end over the same RotationManager and DistributionSimulation as the console menu."""

    def __init__(
        self,
        root: tk.Tk,
        rotation_manager: RotationManager,
        simulation: DistributionSimulation,
        step_delay_ms: int | None = None,
    ) -> None:
        if not isinstance(rotation_manager, RotationManager):
            raise TypeError("rotation_manager must be a RotationManager instance.")
        if not isinstance(simulation, DistributionSimulation):
            raise TypeError("simulation must be a DistributionSimulation instance.")
        self.root = root
        self.rotation_manager = rotation_manager
        self.simulation = simulation
        # A fixed delay (tests use 1 ms) overrides the speed picker for both animation and pauses
        self._fixed_delay_ms = step_delay_ms
        self.speed = DEFAULT_SPEED
        self.busy = False
        self._closed = False
        self._pending_job: str | None = None
        self._ambient_job: str | None = None
        self._manual_turns = 0
        self._turns_played = 0
        self._log_lines: tuple[str, ...] = ()
        self._log_colors: tuple[str, ...] = ()
        self._selected_id: object = None
        self._trace_rank: dict[object, int] = {}
        self._trace_upto = -1

        self._water_level = WATER_FULL
        self._wave_phase = 0.0
        choose_ui_font(root)
        self._ant_offset = 0
        self._wave_item: int | None = None
        self._tile_items = FixedArray(1)
        self._tile_cache = FixedArray(1)
        self._shown_stats = {"queue": 0.0, "stack": 0.0, "liters": 0.0, "turns": 0.0}

        self.queue_tween = Tween(root)
        self.stack_tween = Tween(root)
        self.water_tween = Tween(root)
        self.stats_tween = Tween(root)

        self._build_window()
        self.refresh()
        self._ambient_tick()

    # ================= layout =================
    def _build_window(self) -> None:
        self.root.title("Village Borehole - Water Distribution Rotation")
        self.root.configure(background=PAGE)
        self.root.minsize(1140, 660)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure(".", font=ui_font(10), background=PAGE, foreground=INK)
        style.configure("Section.TLabel", font=ui_font(9, "semibold"), foreground=SECTION, background=PAGE)
        style.configure("Vertical.TScrollbar", background="#e4e8ec", troughcolor=CARD, bordercolor=CARD,
                        arrowcolor=MUTED, relief="flat")
        style.configure("TNotebook", background=PAGE, borderwidth=0, tabmargins=(0, 0, 0, 0))
        style.configure("TNotebook.Tab", font=ui_font(9, "semibold"), padding=(14, 5), background="#e4e8ec",
                        foreground=MUTED, bordercolor=LINE, lightcolor="#e4e8ec")
        style.map("TNotebook.Tab", background=(("selected", CARD),), foreground=(("selected", INK),),
                  lightcolor=(("selected", CARD),))

        self.header = tk.Canvas(self.root, height=60, background=CARD, highlightthickness=0)
        self.header.grid(row=0, column=0, columnspan=3, sticky="ew")
        self.header.bind("<Configure>", lambda _event: self._draw_header(full=True))

        self._build_controls()
        self._build_centre()
        self._build_side_panel()
        self._build_status_bar()

        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(1, weight=1)
        for key in "123456789":
            self.root.bind(f"<Key-{key}>", lambda _event, k=key: self._shortcut(k))
        for key in "rR":
            self.root.bind(f"<Key-{key}>", lambda _event: self._shortcut("R"))

    def _build_controls(self) -> None:
        panel = tk.Frame(self.root, background=PAGE, padx=12, pady=6)
        panel.grid(row=1, column=0, sticky="n")
        sections = (
            ("SETUP", (
                ("1", "Register families", "Load 100 families into the queue", self.register_families),
                ("R", "Reset everything", "Start the whole cycle again from zero", self.reset_rotation),
            )),
            ("TURNS", (
                ("2", "Serve next family", "Front gets 20 L, then moves to rear", self.serve_turn),
                ("3", "Family absent", "Front leaves the queue, onto the Stack", self.record_missed_turn),
                ("4", "Recover missed family", "Pop the Stack, re-enqueue at the rear", self.recover_missed_turn),
            )),
            ("BOREHOLE", (
                ("5", "Water shortage switch", "Stays pressed while the borehole is dry", self.toggle_shortage),
            )),
            ("TRACE & SIMULATE", (
                ("6", "Trace full cycle", "Walk front -> ... -> rear -> front", self.trace_cycle),
                ("7", "Run 7-day simulation", "21 animated turns on the live queue", self.run_simulation),
                ("8", "Key Scenario 1", "Normal week: 3 absences, 1 recovery", self.run_normal_scenario),
                ("9", "Key Scenario 2", "Borehole dry on day 4, resume day 5", self.run_shortage_scenario),
            )),
        )
        self.buttons: dict[str, PushButton] = {}
        row = 0
        for title, entries in sections:
            ttk.Label(panel, text=title, style="Section.TLabel").grid(row=row, column=0, sticky="w",
                                                                     pady=(0 if row == 0 else 9, 3))
            row += 1
            for key, name, hint, command in entries:
                button = PushButton(panel, key, name, hint, command, PAGE, on_hover=self._hint)
                button.grid(row=row, column=0, pady=2)
                self.buttons[key] = button
                row += 1


    def _build_centre(self) -> None:
        frame = tk.Frame(self.root, background=PAGE, pady=6)
        frame.grid(row=1, column=1, sticky="n")
        title_row = tk.Frame(frame, background=PAGE)
        title_row.pack(fill="x")
        ttk.Label(title_row, text="CIRCULAR QUEUE  (front -> rear)",
                  style="Section.TLabel").pack(side="left", anchor="s")
        self.speed_control = SegmentedControl(title_row, tuple(SPEEDS), DEFAULT_SPEED, self._set_speed, PAGE,
                                              width=186, height=28)
        self.speed_control.pack(side="right")
        tk.Label(title_row, text="Animation speed", background=PAGE, foreground=MUTED,
                 font=ui_font(9)).pack(side="right", padx=(0, 8))
        self.queue_canvas = tk.Canvas(frame, width=PANEL_WIDTH, height=QUEUE_HEIGHT, background=CARD,
                                      highlightthickness=1, highlightbackground=LINE)
        self.queue_canvas.pack(pady=(4, 10))
        ttk.Label(frame, text="FAMILY BOARD  (FixedArray of 100, litres received)",
                  style="Section.TLabel").pack(anchor="w")
        self.board_canvas = tk.Canvas(frame, width=PANEL_WIDTH, height=BOARD_HEIGHT, background=CARD,
                                      highlightthickness=1, highlightbackground=LINE)
        self.board_canvas.pack(pady=(4, 0))
        self.board_canvas.bind("<Motion>", self._board_hover)
        self.board_canvas.bind("<Leave>", lambda _event: self.board_canvas.delete("tip"))
        self.board_canvas.bind("<ButtonRelease-1>", self._board_click)
        self._build_tiles()

    def _build_tiles(self) -> None:
        """Create every tile once; later frames only recolour or move them, which keeps animation smooth."""
        canvas = self.board_canvas
        capacity = self.rotation_manager.registry.get_all_families().capacity()
        self._tile_items = FixedArray(capacity)
        self._tile_cache = FixedArray(capacity)
        for _ in range(capacity):
            box = canvas.create_rectangle(0, 0, 0, 0, state="hidden", tags=("tile",))
            number = canvas.create_text(0, 0, text="", font=ui_font(9, "semibold"), fill=INK, state="hidden")
            liters = canvas.create_text(0, 0, text="", font=ui_font(8), fill=MUTED, state="hidden")
            self._tile_items.add((box, number, liters))
            self._tile_cache.add(None)

        legend_y = BOARD_Y0 + 10 * TILE_H + 20
        legend = (
            ("waiting", "#ffffff", TILE_LINE), ("20 L", "#d6ecfd", TILE_LINE), ("40 L", "#b0d9fa", TILE_LINE),
            ("60 L+", "#86c4f5", TILE_LINE), ("missed", MISSED_FILL, MISSED_LINE),
            ("front", "#ffffff", FRONT_COLOR), ("rear", "#ffffff", REAR_COLOR),
        )
        x = BOARD_X0 + 2
        for text, fill, outline in legend:
            canvas.create_rectangle(x, legend_y - 6, x + 14, legend_y + 6, fill=fill, outline=outline,
                                    width=2 if outline in (FRONT_COLOR, REAR_COLOR) else 1)
            canvas.create_text(x + 19, legend_y, text=text, anchor="w", font=ui_font(9), fill=MUTED)
            x += 74
        self._empty_board_item = canvas.create_text(
            PANEL_WIDTH / 2, BOARD_Y0 + 5 * TILE_H, text="No families yet - press 1  Register families",
            font=ui_font(12, "semibold"), fill=MUTED,
        )

    def _build_side_panel(self) -> None:
        panel = tk.Frame(self.root, background=PAGE, padx=12, pady=6)
        panel.grid(row=1, column=2, sticky="ns")

        ttk.Label(panel, text="MISSED-TURN STACK (LIFO)", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        self.stack_canvas = tk.Canvas(panel, width=310, height=176, background=CARD, highlightthickness=1,
                                      highlightbackground=LINE)
        self.stack_canvas.grid(row=1, column=0, pady=(4, 10))

        self.tabs = ttk.Notebook(panel)
        self.tabs.grid(row=2, column=0, sticky="nsew", pady=(0, 10))
        self.log_var = tk.StringVar(value=())
        self.log_list = self._make_list(self.tabs, self.log_var, "Turn log (newest first)")
        self.family_var = tk.StringVar(value=())
        self.family_list = self._make_list(self.tabs, self.family_var, "Families & litres",
                                           header=TABLE_FORMAT.format("ID", "STATUS", "LITRES", "S/M", "QUEUE"))
        self.family_list.bind("<<ListboxSelect>>", self._family_selected)

        ttk.Label(panel, text="LAST REPORT", style="Section.TLabel").grid(row=3, column=0, sticky="w")
        self.report_var = tk.StringVar(value="Run the simulation or a key scenario\nto see its report here.")
        report_frame = tk.Frame(panel, background=CARD, highlightthickness=1, highlightbackground=LINE)
        report_frame.grid(row=4, column=0, sticky="ew", pady=(4, 0))
        tk.Label(report_frame, textvariable=self.report_var, background=CARD, foreground=INK, justify="left",
                 anchor="w", font=mono_font(9), padx=12, pady=8, width=41).pack(fill="x")
        panel.rowconfigure(2, weight=1)

    def _make_list(self, notebook: ttk.Notebook, variable: tk.StringVar, title: str,
                   header: str | None = None) -> tk.Listbox:
        page = tk.Frame(notebook, background=CARD, highlightthickness=1, highlightbackground=LINE)
        notebook.add(page, text=title)
        row = 0
        if header is not None:
            tk.Label(page, text=header, background=STAT_FILL, foreground=SECTION, anchor="w",
                     font=mono_font(9, "bold"), padx=6, pady=3).grid(row=0, column=0, columnspan=2, sticky="ew")
            row = 1
        listbox = tk.Listbox(
            page, listvariable=variable, height=7 if header is None else 6, width=42, font=mono_font(9),
            activestyle="none", borderwidth=0, highlightthickness=0, background=CARD,
            selectbackground="#e1e8ef", selectforeground=INK, exportselection=False,
        )
        scrollbar = ttk.Scrollbar(page, orient="vertical", command=listbox.yview)
        listbox.configure(yscrollcommand=scrollbar.set)
        listbox.grid(row=row, column=0, sticky="nsew", padx=(8, 0), pady=5)
        scrollbar.grid(row=row, column=1, sticky="ns")
        page.rowconfigure(row, weight=1)
        return listbox

    def _build_status_bar(self) -> None:
        bar = tk.Frame(self.root, background=CARD, highlightthickness=1, highlightbackground=LINE)
        bar.grid(row=2, column=0, columnspan=3, sticky="ew")
        self.status_dot = tk.Canvas(bar, width=14, height=14, background=CARD, highlightthickness=0)
        self.status_dot.pack(side="left", padx=(14, 6), pady=6)
        self.status_var = tk.StringVar(value="Start with 1  Register families (or press the 1 key).")
        tk.Label(bar, textvariable=self.status_var, background=CARD, foreground=INK, font=ui_font(10)).pack(side="left")
        tk.Label(bar, text="Keys 1-9 and R press the buttons  |  hover or click a family for its litres",
                 background=CARD, foreground=MUTED, font=ui_font(9)).pack(side="right", padx=14)
        self._set_status_color("info")

    # ================= header & stats =================
    def _draw_header(self, full: bool = False) -> None:
        canvas = self.header
        width = max(canvas.winfo_width(), 1140)
        if full:
            canvas.delete("all")
            canvas.create_line(0, 59, width, 59, fill=LINE)
            canvas.create_polygon(32, 10, 43, 28, 41, 40, 32, 45, 23, 40, 21, 28, smooth=True, splinesteps=24,
                                  fill=WATER, outline=blend_color(WATER, CARD, 0.45), width=2)
            canvas.create_text(56, 20, text="Village Borehole - Water Rotation", anchor="w", fill=INK,
                               font=ui_font(15, "bold"))
            canvas.create_text(56, 42, anchor="w", fill=MUTED, font=ui_font(9),
                               text=f"{TOTAL_FAMILIES} families  |  20 L per turn  |  7 days x 3 turns  |  offline")
        canvas.delete("stats")

        active = self.rotation_manager.borehole.is_active()
        cards = (
            ("In queue", f"{round(self._shown_stats['queue'])}"),
            ("On Stack", f"{round(self._shown_stats['stack'])}"),
            ("Dispensed", f"{round(self._shown_stats['liters'])} L"),
            ("Turns", f"{round(self._shown_stats['turns'])}"),
            ("Borehole", "ACTIVE" if active else "DRY"),
        )
        card_width, gap = 112, 8
        x = width - 12 - len(cards) * card_width - (len(cards) - 1) * gap
        for label, value in cards:
            dry_card = label == "Borehole" and not active
            soft_rounded_rect(canvas, (x, 8, x + card_width, 52), 8, "#fdeeee" if dry_card else STAT_FILL, CARD,
                              outline=DRY_COLOR if dry_card else LINE, tags=("stats",))
            canvas.create_text(x + 12, 19, text=label.upper(), anchor="w", fill=MUTED,
                               font=ui_font(8, "semibold"), tags=("stats",))
            canvas.create_text(x + 12, 37, text=value, anchor="w", fill=DRY_COLOR if dry_card else INK,
                               font=ui_font(13, "bold"), tags=("stats",))
            x += card_width + gap

    def _true_stats(self) -> dict[str, float]:
        registry = self.rotation_manager.registry
        liters = sum(registry.get_family_by_index(index).total_liters_received
                     for index in range(registry.total_registered()))
        return {
            "queue": self.rotation_manager.queue_size(),
            "stack": self.rotation_manager.missed_stack_size(),
            "liters": liters,
            "turns": self._turns_played,
        }

    def _update_stats(self) -> None:
        target = self._true_stats()
        self.stat_vars = {
            "queue": str(target["queue"]),
            "stack": str(target["stack"]),
            "liters": f"{target['liters']} L",
            "turns": str(target["turns"]),
        }
        start = dict(self._shown_stats)

        def frame(t: float) -> None:
            eased = ease_out(t)
            for key in start:
                self._shown_stats[key] = lerp(start[key], target[key], eased)
            self._draw_header()

        self.stats_tween.start(380, frame)

    # ================= queue line =================
    def _slot(self, index: int, count: int) -> tuple[float, bool]:
        return line_slot(index, count, FRONT_SHOWN, SLOT_X0, SLOT_STEP, ELLIPSIS_X, REAR_X)

    def _static_cards(self, snapshot: FixedArray) -> tuple[tuple, ...]:
        count = snapshot.size()
        return tuple(
            (index, snapshot.get(index), self._slot(index, count)[0], LINE_Y, 1.0)
            for index in range(count)
            if self._slot(index, count)[1]
        )

    def _moving_cards(self, snapshot: FixedArray, old_count: int, old_index_of, phase: float,
                      hop_index: int = -1, hop_height: float = 0.0) -> tuple[tuple, ...]:
        """Cards sliding from their old line position to the new one; hidden ends grow out of the ellipsis."""
        count = snapshot.size()

        def cards():
            hopping = None
            for index in range(count):
                old_index = old_index_of(index)
                if old_index is None:
                    continue
                start_x, was_shown = self._slot(old_index, old_count)
                end_x, is_shown = self._slot(index, count)
                if not was_shown and not is_shown:
                    continue
                scale = lerp(1.0 if was_shown else 0.0, 1.0 if is_shown else 0.0, phase)
                # Cards keep their old front/rear colours until they are halfway to the new place
                role = old_index if phase < 0.5 else index
                card = (role, snapshot.get(index), lerp(start_x, end_x, phase), LINE_Y, scale)
                if index == hop_index:
                    hopping = (role, card[1], card[2], LINE_Y + arc_offset(phase, hop_height), 1.0)
                    continue
                yield card
            if hopping is not None:
                yield hopping

        return tuple(cards())

    def render_queue(self, cards: tuple[tuple, ...] | None = None, overlay=None, caption: str | None = None,
                     highlight_upto: int = -1) -> None:
        canvas = self.queue_canvas
        canvas.delete("all")
        snapshot = self.rotation_manager.get_queue_snapshot()
        active = self.rotation_manager.borehole.is_active()
        count = snapshot.size()
        self._draw_tank(active)

        if count == 0:
            canvas.create_text(PANEL_WIDTH / 2 + 30, LINE_Y, text="The queue is empty", font=ui_font(12, "semibold"),
                               fill=MUTED)
            if overlay is not None:
                overlay(canvas)
            return

        front_id = snapshot.get(0).family_id
        rear_id = snapshot.get(count - 1).family_id
        if caption is not None:
            canvas.create_text(PANEL_WIDTH / 2 + 30, 12, text=caption, font=ui_font(9, "semibold"), fill=INK)
        elif active:
            canvas.create_text(PANEL_WIDTH / 2 + 30, 12, font=ui_font(9, "semibold"), fill=INK,
                               text=f"front -> {front_id}      rear -> {rear_id}      size {count}")
        else:
            soft_rounded_rect(canvas, (PANEL_WIDTH / 2 - 100, 3, PANEL_WIDTH / 2 + 160, 21), 8, "#fff0f0", CARD,
                              outline=DRY_COLOR)
            canvas.create_text(PANEL_WIDTH / 2 + 30, 12, text="ROTATION PAUSED - BOREHOLE DRY",
                               font=ui_font(9, "bold"), fill=DRY_COLOR)

        self._draw_links(count, active)
        self._draw_rear_next(count, front_id)
        front_x = self._slot(0, count)[0]
        rear_x = self._slot(count - 1, count)[0]
        if count == 1:
            self._draw_pill("front = rear", front_x, FRONT_COLOR, 44)
        else:
            self._draw_pill("front", front_x, FRONT_COLOR)
            self._draw_pill("rear", rear_x, REAR_COLOR)

        for index, family, x, y, scale in cards if cards is not None else self._static_cards(snapshot):
            fill = None
            if highlight_upto >= 0 and index <= highlight_upto:
                fill = TRACE_STRONG if index == highlight_upto else TRACE_SOFT
            self._draw_card(index, family, x, y, scale, count, fill)
        if overlay is not None:
            overlay(canvas)

    def _draw_tank(self, active: bool) -> None:
        canvas = self.queue_canvas
        canvas.create_line(TANK_X, TANK_TOP, TANK_X, TANK_TOP - 10, fill=CARD_LINE, width=4)
        soft_rounded_rect(canvas, (TANK_LEFT, TANK_TOP, TANK_RIGHT, TANK_BOTTOM), 10, "#f7f9fa", CARD,
                          outline=CARD_LINE, width=2)
        surface = self._water_surface()
        canvas.create_rectangle(TANK_LEFT + 4, surface, TANK_RIGHT - 4, TANK_BOTTOM - 5, outline="",
                                fill=WATER if active else DRY_WATER)
        self._wave_item = canvas.create_line(*self._wave_points(surface), width=2, smooth=True, splinesteps=16,
                                             fill=WATER_DEEP if active else DRY_COLOR)
        canvas.create_text(TANK_X, TANK_BOTTOM + 12, text="BOREHOLE" if active else "DRY",
                           font=ui_font(8, "semibold"), fill=MUTED if active else DRY_COLOR)

    def _water_surface(self) -> float:
        return TANK_BOTTOM - 5 - (TANK_BOTTOM - TANK_TOP - 10) * self._water_level

    def _wave_points(self, surface: float) -> tuple[float, ...]:
        left = TANK_LEFT + 4
        span = TANK_RIGHT - TANK_LEFT - 8
        return tuple(
            value
            for step in range(7)
            for value in (left + span * step / 6, surface + 2 * math.sin(self._wave_phase + step * 1.1))
        )

    def _draw_links(self, count: int, active: bool) -> None:
        """The `next` arrows between neighbouring cards; they march while the borehole is dry."""
        canvas = self.queue_canvas
        color = LINK_COLOR if active else DRY_COLOR
        dash = () if active else (5, 3)
        shown = tuple(index for index in range(count) if self._slot(index, count)[1])
        for position in range(len(shown) - 1):
            left_x = self._slot(shown[position], count)[0] + CARD_HALF_W + 3
            right_x = self._slot(shown[position + 1], count)[0] - CARD_HALF_W - 3
            if shown[position + 1] != shown[position] + 1:
                canvas.create_line(left_x, LINE_Y, ELLIPSIS_X - 13, LINE_Y, fill=color, width=2, dash=dash,
                                   tags=("link",))
                canvas.create_text(ELLIPSIS_X, LINE_Y - 2, text="...", font=ui_font(12), fill=MUTED)
                canvas.create_text(ELLIPSIS_X, LINE_Y + 15, text=f"+{count - FRONT_SHOWN - 1}",
                                   font=ui_font(9), fill=MUTED)
                left_x = ELLIPSIS_X + 13
            canvas.create_line(left_x, LINE_Y, right_x, LINE_Y, fill=color, width=2, arrow="last", dash=dash,
                               tags=("link",))

    def _draw_rear_next(self, count: int, front_id: object) -> None:
        canvas = self.queue_canvas
        front_x = self._slot(0, count)[0]
        rear_x = self._slot(count - 1, count)[0]
        low = LINE_Y + CARD_HALF_H + 2
        if count == 1:
            points = (front_x + 10, low, front_x + 40, low + 26, front_x - 40, low + 26, front_x - 10, low)
        else:
            points = (rear_x, low, rear_x, low + 28, front_x, low + 28, front_x, low)
        # A wide faint copy under the curve softens its stair-stepped edge
        canvas.create_line(*points, smooth=True, splinesteps=40, fill=blend_color(POINTER, CARD, 0.75), width=4,
                           capstyle="round")
        canvas.create_line(*points, smooth=True, splinesteps=40, fill=POINTER, width=2, arrow="last",
                           capstyle="round")
        canvas.create_text((front_x + max(rear_x, front_x + 120)) / 2, low + 42, font=ui_font(9, "semibold"),
                           fill=POINTER, text=f"rear.next = front ({front_id})  -  the circle closes")

    def _draw_pill(self, name: str, x: float, color: str, half_width: float = 24) -> None:
        canvas = self.queue_canvas
        soft_rounded_rect(canvas, (x - half_width, 26, x + half_width, 43), 7, color, CARD)
        canvas.create_text(x, 34.5, text=name, font=ui_font(9, "semibold"), fill="#ffffff")
        canvas.create_line(x, 43, x, LINE_Y - CARD_HALF_H - 1, fill=color, width=2, arrow="last")

    def _draw_card(self, index: int, family: object, x: float, y: float, scale: float, count: int,
                   fill: str | None = None) -> None:
        if scale < 0.05:
            return
        canvas = self.queue_canvas
        if fill is None:
            fill = MISSED_FILL if family.status == FAMILY_MISSED else litre_fill(family.total_liters_received)
        outline, width = CARD_LINE, 1.5
        if index == 0:
            outline, width = FRONT_COLOR, 2.5
        elif index == count - 1:
            outline, width = REAR_COLOR, 2.5
        half_w, half_h = CARD_HALF_W * scale, CARD_HALF_H * scale
        soft_rounded_rect(canvas, (x - half_w, y - half_h, x + half_w, y + half_h), 8 * scale, fill, CARD,
                          outline=outline, width=width)
        if scale > 0.6:
            canvas.create_text(x, y - 8, text=short_id(family.family_id), font=ui_font(11, "bold"), fill=INK)
            canvas.create_text(x, y + 11, text=f"{family.total_liters_received} L", font=ui_font(9), fill=MUTED)

    # ================= family board =================
    def render_board(self, reveal: float | None = None, flash: tuple[object, float, str] | None = None) -> None:
        """Update only the tiles whose look changed; `reveal` pops tiles in, `flash` pulses one family's tile."""
        registry = self.rotation_manager.registry
        registered = registry.total_registered()
        snapshot = self.rotation_manager.get_queue_snapshot()
        front_id = snapshot.get(0).family_id if snapshot.size() else None
        rear_id = snapshot.get(snapshot.size() - 1).family_id if snapshot.size() else None
        self.board_canvas.itemconfigure(self._empty_board_item, state="hidden" if registered else "normal")

        for index in range(self._tile_items.size()):
            if index >= registered:
                self._hide_tile(index)
                continue
            family = registry.get_family_by_index(index)
            scale = 1.0
            if reveal is not None:
                scale = ease_out_back(clamp01((reveal - 0.75 * index / registered) / 0.25))
            fill = MISSED_FILL if family.status == FAMILY_MISSED else litre_fill(family.total_liters_received)
            rank = self._trace_rank.get(family.family_id, -1)
            if 0 <= rank <= self._trace_upto:
                fill = TRACE_STRONG if rank == self._trace_upto else TRACE_SOFT
            if flash is not None and flash[0] == family.family_id:
                fill = blend_color(fill, flash[2], flash[1])

            outline, width = (MISSED_LINE, 1) if family.status == FAMILY_MISSED else (TILE_LINE, 1)
            if family.family_id == self._selected_id:
                outline, width = POINTER, 3
            elif family.family_id == front_id:
                outline, width = FRONT_COLOR, 2
            elif family.family_id == rear_id:
                outline, width = REAR_COLOR, 2
            self._update_tile(index, family, scale, fill, outline, width)

    def _update_tile(self, index: int, family: object, scale: float, fill: str, outline: str, width: int) -> None:
        liters = family.total_liters_received
        state = (round(scale, 2), fill, outline, width, liters)
        if self._tile_cache.get(index) == state:
            return
        self._tile_cache.set(index, state)

        row, column = grid_cell(index, BOARD_COLUMNS)
        center_x = BOARD_X0 + column * TILE_W + TILE_W / 2
        center_y = BOARD_Y0 + row * TILE_H + TILE_H / 2
        half_w, half_h = (TILE_W / 2 - 2) * scale, (TILE_H / 2 - 2) * scale
        box, number, liters_item = self._tile_items.get(index)
        canvas = self.board_canvas
        canvas.coords(box, center_x - half_w, center_y - half_h, center_x + half_w, center_y + half_h)
        canvas.itemconfigure(box, fill=fill, outline=outline, width=width, state="normal" if scale > 0.02 else "hidden")
        text_state = "normal" if scale > 0.7 else "hidden"
        canvas.coords(number, center_x, center_y - 6.5)
        canvas.itemconfigure(number, text=short_id(family.family_id), state=text_state)
        canvas.coords(liters_item, center_x, center_y + 7)
        canvas.itemconfigure(liters_item, text=f"{liters} L", state=text_state,
                             fill=INK if liters else FAINT)

    def _hide_tile(self, index: int) -> None:
        if self._tile_cache.get(index) is None:
            return
        self._tile_cache.set(index, None)
        for item in self._tile_items.get(index):
            self.board_canvas.itemconfigure(item, state="hidden")

    def tile_text(self, index: int) -> tuple[str, str]:
        _box, number, liters = self._tile_items.get(index)
        return self.board_canvas.itemcget(number, "text"), self.board_canvas.itemcget(liters, "text")

    def _tile_at(self, x: float, y: float) -> int:
        return cell_index_at(x, y, (BOARD_X0, BOARD_Y0), (TILE_W, TILE_H), BOARD_COLUMNS,
                             self.rotation_manager.registry.total_registered())

    def _board_hover(self, event) -> None:
        canvas = self.board_canvas
        canvas.delete("tip")
        index = self._tile_at(event.x, event.y)
        if index < 0:
            return
        lines = self._family_details(index)
        row, column = grid_cell(index, BOARD_COLUMNS)
        box_x = min(BOARD_X0 + (column + 1) * TILE_W + 4, PANEL_WIDTH - 214)
        if column >= 6:
            box_x = BOARD_X0 + column * TILE_W - 214
        box_y = min(BOARD_Y0 + row * TILE_H, BOARD_HEIGHT - 82)
        soft_rounded_rect(canvas, (box_x, box_y, box_x + 214, box_y + 82), 8, POINTER, CARD, tags=("tip",))
        for line_index, text in enumerate(lines):
            canvas.create_text(box_x + 12, box_y + 14 + line_index * 18, text=text, anchor="w", tags=("tip",),
                               fill="#ffffff" if line_index < 2 else "#d3dae1",
                               font=ui_font(10, "semibold") if line_index == 0 else ui_font(9))

    def _family_details(self, index: int) -> tuple[str, str, str, str]:
        family = self.rotation_manager.registry.get_family_by_index(index)
        position = self._queue_positions().get(family.family_id)
        where = f"queue position {position} of {self.rotation_manager.queue_size()}" if position \
            else "waiting on the missed-turn Stack"
        return (
            f"{family.family_id}  -  {family.head_name}",
            f"{family.total_liters_received} L received  ({family.status})",
            f"served {family.turns_served}x  |  missed {family.turns_missed}x",
            where,
        )

    def _board_click(self, event) -> None:
        index = self._tile_at(event.x, event.y)
        if index < 0:
            return
        self._select_family(index)
        self.family_list.selection_clear(0, "end")
        self.family_list.selection_set(index)
        self.family_list.see(index)
        self.tabs.select(1)

    def _family_selected(self, _event) -> None:
        selection = self.family_list.curselection()
        if selection:
            self._select_family(selection[0])

    def _select_family(self, index: int) -> None:
        family = self.rotation_manager.registry.get_family_by_index(index)
        self._selected_id = family.family_id
        details = self._family_details(index)
        self._say(f"{details[0]}: {details[1]}, {details[2]}, {details[3]}.")
        self.render_board()

    def _queue_positions(self) -> dict[object, int]:
        snapshot = self.rotation_manager.get_queue_snapshot()
        return {snapshot.get(index).family_id: index + 1 for index in range(snapshot.size())}

    def _refresh_family_table(self) -> None:
        registry = self.rotation_manager.registry
        positions = self._queue_positions()

        def row(index: int) -> str:
            family = registry.get_family_by_index(index)
            position = positions.get(family.family_id)
            return TABLE_FORMAT.format(
                str(family.family_id), family.status, f"{family.total_liters_received} L",
                f"{family.turns_served}/{family.turns_missed}", f"#{position}" if position else "Stack",
            )

        count = registry.total_registered()
        self.family_var.set(tuple(row(index) for index in range(count)))
        for index in range(count):
            missed = registry.get_family_by_index(index).status == FAMILY_MISSED
            self.family_list.itemconfigure(index, foreground=MISSED_INK if missed else INK)

    # ================= stack drawing =================
    def render_stack(self, shift: float = 0.0, ghost: tuple[str, float, float] | None = None,
                     slide_first: float = 0.0) -> None:
        """Draw `top -> ... -> NULL`; `shift` offsets rows vertically, `ghost` draws a box leaving the Stack."""
        canvas = self.stack_canvas
        canvas.delete("all")
        snapshot = self.rotation_manager.get_missed_stack_snapshot()
        canvas.create_text(30, 26, text="top", font=ui_font(10, "semibold"), fill=POINTER)
        canvas.create_line(48, 26, 92, 26, fill=POINTER, width=2, arrow="last")

        if snapshot.is_empty():
            canvas.create_text(126, 26, text="NULL", font=ui_font(10, "semibold"), fill=INK)
            canvas.create_text(155, 105, text="No missed turns yet", fill=MUTED)
        else:
            shown = min(snapshot.size(), STACK_ROWS_SHOWN)
            for index in range(shown):
                y = 26 + index * STACK_ROW_GAP + shift
                x_offset = 180 * (1 - ease_out(slide_first)) if index == 0 and slide_first else 0
                self._draw_stack_box(snapshot.get(index), 94 + x_offset, y, index == 0)
                if index < shown - 1:
                    bend = y + STACK_ROW_GAP / 2
                    canvas.create_line(222, y + 15, 222, bend, 144, bend, 144, y + STACK_ROW_GAP - 15,
                                       fill=POINTER, arrow="last")
            y = 26 + shown * STACK_ROW_GAP + shift
            last_y = y - STACK_ROW_GAP
            hidden = snapshot.size() - shown
            if hidden > 0:
                canvas.create_line(222, last_y + 15, 222, y - 8, fill=POINTER, dash=(3, 3))
                canvas.create_text(222, y, text=f"... {hidden} more ...", fill=MUTED)
                y += 22
            else:
                canvas.create_line(222, last_y + 15, 222, y - 10, fill=POINTER, arrow="last")
            canvas.create_text(222, y, text="NULL", font=ui_font(10, "semibold"), fill=INK)

        if ghost is not None:
            family_id, x, y = ghost
            self._draw_stack_box(self.rotation_manager.registry.find_family_by_id(family_id), x, y, True)

    def _draw_stack_box(self, family: object, x: float, y: float, highlight: bool) -> None:
        canvas = self.stack_canvas
        canvas.create_rectangle(x, y - 15, x + 108, y + 15, fill=STACK_TOP_FILL if highlight else CARD,
                                outline=CARD_LINE)
        canvas.create_rectangle(x + 108, y - 15, x + 148, y + 15, fill="#f7f9fa", outline=CARD_LINE)
        canvas.create_text(x + 54, y - 6, text=str(family.family_id), font=ui_font(10, "semibold"), fill=INK)
        canvas.create_text(x + 54, y + 9, text=f"{family.total_liters_received} L so far", font=ui_font(8),
                           fill=MUTED)
        canvas.create_text(x + 128, y, text="next", font=ui_font(8), fill=MUTED)

    # ================= refresh & ambient =================
    def refresh(self) -> None:
        self.render_queue()
        self.render_board()
        self.render_stack()
        self._refresh_family_table()
        self._update_stats()
        self._update_buttons()

    def _update_buttons(self) -> None:
        for key, button in self.buttons.items():
            # The shortage switch stays live during a run so the pause can be shown mid-simulation
            button.set_enabled(not self.busy or key == "5")
        self.buttons["5"].set_latched(not self.rotation_manager.borehole.is_active())

    def _ambient_tick(self) -> None:
        """Gentle idle motion: waves in the tank and marching `next` arrows while the borehole is dry."""
        if self._closed:
            return
        self._wave_phase += 0.35
        canvas = self.queue_canvas
        if self._wave_item is not None and not self.queue_tween.is_running():
            canvas.coords(self._wave_item, *self._wave_points(self._water_surface()))
        if not self.rotation_manager.borehole.is_active():
            self._ant_offset = self._ant_offset - 1 if self._ant_offset > -1000 else 0
            canvas.itemconfigure("link", dashoffset=self._ant_offset)
        self._ambient_job = self.root.after(AMBIENT_MS, self._ambient_tick)

    # ================= animations =================
    def _durations(self) -> tuple[int, int]:
        if self._fixed_delay_ms is not None:
            return self._fixed_delay_ms, self._fixed_delay_ms
        return SPEEDS[self.speed]

    def _finish_animations(self) -> None:
        self.queue_tween.finish()
        self.stack_tween.finish()

    def _animate_register(self, on_done=None) -> None:
        snapshot = self.rotation_manager.get_queue_snapshot()

        def frame(t: float) -> None:
            cards = tuple(
                (index, family, x, y, ease_out_back(clamp01(t * 2.2 - 1.2 * slot / 7)))
                for slot, (index, family, x, y, _scale) in enumerate(self._static_cards(snapshot))
            )
            self.render_queue(cards)
            self.render_board(reveal=t)

        self.queue_tween.start(self._durations()[0] * 2, frame, self._after_animation(on_done))

    def _animate_served(self, family_id: object, on_done=None) -> None:
        """A drop flies from the borehole to the front card, then the front hops over the line to the rear."""
        snapshot = self.rotation_manager.get_queue_snapshot()
        count = snapshot.size()
        front_x = self._slot(0, count)[0]

        def old_index_of(index: int) -> int:
            return index + 1 if index < count - 1 else 0

        def drop(canvas: tk.Canvas, t: float) -> None:
            x = lerp(TANK_X, front_x, t)
            y = lerp(TANK_TOP - 12, LINE_Y - CARD_HALF_H - 4, t) + arc_offset(t, 30)
            size = 6
            shape = (x, y - size * 1.6, x + size, y, x + size * 0.7, y + size * 0.8, x, y + size,
                     x - size * 0.7, y + size * 0.8, x - size, y)
            canvas.create_polygon(*shape, smooth=True, splinesteps=24, fill=WATER, outline=blend_color(WATER, CARD, 0.4),
                                  width=2)

        def splash(canvas: tk.Canvas, t: float) -> None:
            canvas.create_text(front_x, LINE_Y - CARD_HALF_H - 10 - 22 * ease_out(t), text="+20 L",
                               font=ui_font(10, "bold"), fill=blend_color(WATER_DEEP, "#ffffff", t))

        def frame(t: float) -> None:
            if t < 0.4:
                self.render_queue(self._moving_cards(snapshot, count, old_index_of, 0.0),
                                  overlay=lambda canvas: drop(canvas, ease_in_out(t / 0.4)))
                return
            phase = ease_in_out((t - 0.4) / 0.6)
            self.render_queue(self._moving_cards(snapshot, count, old_index_of, phase, count - 1, 46),
                              overlay=lambda canvas: splash(canvas, (t - 0.4) / 0.6))
            self.render_board(flash=(family_id, 1 - phase, FLASH_SERVED))

        self.queue_tween.start(self._durations()[0], frame, self._after_animation(on_done))

    def _animate_paused(self, on_done=None) -> None:
        """No water: a red cross pops out of the dry tank and the front card shakes but keeps its place."""
        snapshot = self.rotation_manager.get_queue_snapshot()

        def frame(t: float) -> None:
            shake = 5 * math.sin(t * math.pi * 6) * (1 - t)
            cards = tuple(
                (index, family, x + (shake if index == 0 else 0), y, scale)
                for index, family, x, y, scale in self._static_cards(snapshot)
            )

            def cross(canvas: tk.Canvas) -> None:
                if t < 0.6:
                    canvas.create_text(TANK_X, TANK_TOP - 16 - 18 * ease_out(t / 0.6), text="x",
                                       font=ui_font(14, "bold"), fill=DRY_COLOR)

            self.render_queue(cards, overlay=cross)

        self.queue_tween.start(self._durations()[0], frame, self._after_animation(on_done))

    def _animate_missed(self, family_id: object, old_count: int, on_done=None) -> None:
        """The absent front card drops off the line towards the Stack while the others step forward."""
        snapshot = self.rotation_manager.get_queue_snapshot()
        family = self.rotation_manager.registry.find_family_by_id(family_id)
        start_x = self._slot(0, old_count)[0]

        def ghost(canvas: tk.Canvas, t: float) -> None:
            eased = ease_in_out(t)
            x = lerp(start_x, PANEL_WIDTH + 40, eased)
            y = LINE_Y + arc_offset(t, 40) + 20 * eased
            soft_rounded_rect(canvas, (x - 22, y - 20, x + 22, y + 20), 8, MISSED_FILL, CARD, outline=FLASH_MISSED,
                              width=2)
            canvas.create_text(x, y - 5, text=short_id(family_id), font=ui_font(10, "bold"), fill=MISSED_INK)
            canvas.create_text(x, y + 10, text="absent", font=ui_font(8), fill=MISSED_INK)

        def frame(t: float) -> None:
            phase = ease_in_out(t)
            self.render_queue(self._moving_cards(snapshot, old_count, lambda index: index + 1, phase),
                              overlay=lambda canvas: ghost(canvas, t))
            self.render_board(flash=(family.family_id, 1 - phase, FLASH_MISSED))
            self.render_stack(shift=-STACK_ROW_GAP * (1 - phase), slide_first=t)

        self.queue_tween.start(self._durations()[0], frame, self._after_animation(on_done))

    def _animate_recovered(self, family_id: object, old_count: int, on_done=None) -> None:
        """The top Stack box slides out and the family drops back in as the new rear card."""
        snapshot = self.rotation_manager.get_queue_snapshot()
        count = snapshot.size()
        family = snapshot.get(count - 1)
        rear_x = self._slot(count - 1, count)[0]

        def old_index_of(index: int) -> int | None:
            return index if index < count - 1 else None

        def frame(t: float) -> None:
            phase = ease_in_out(t)
            arrival = ease_out(clamp01((t - 0.25) / 0.75))
            cards = self._moving_cards(snapshot, old_count, old_index_of, phase) + (
                (count - 1, family, lerp(PANEL_WIDTH + 30, rear_x, arrival), lerp(-10, LINE_Y, arrival),
                 ease_out_back(arrival)),
            )
            self.render_queue(cards)
            self.render_board(flash=(family.family_id, 1 - phase, FLASH_SERVED))
            self.render_stack(shift=STACK_ROW_GAP * (1 - phase), ghost=(family_id, lerp(94, 330, phase), 26))

        self.queue_tween.start(self._durations()[0], frame, self._after_animation(on_done))

    def _animate_water(self, target: float) -> None:
        start = self._water_level

        def frame(t: float) -> None:
            self._water_level = lerp(start, target, ease_in_out(t))
            if not self.queue_tween.is_running():
                self.render_queue()

        self.water_tween.start(700, frame)

    def _after_animation(self, on_done):
        def done() -> None:
            self.render_queue()
            self.render_board()
            self.render_stack()
            self._refresh_family_table()
            if on_done is not None:
                on_done()

        return done

    # ================= helpers =================
    def _families_loaded(self) -> bool:
        if self.rotation_manager.registry.total_registered() > 0:
            return True
        self._say("Register the 100 families first (button 1).", "warn")
        return False

    def _say(self, message: str, tone: str = "info") -> None:
        self.status_var.set(message)
        self._set_status_color(tone)

    def _set_status_color(self, tone: str) -> None:
        self.status_dot.delete("all")
        self.status_dot.create_oval(1, 1, 13, 13, fill=blend_color(STATUS_COLORS[tone], CARD, 0.55), outline="")
        self.status_dot.create_oval(2, 2, 12, 12, fill=STATUS_COLORS[tone], outline="")

    def _hint(self, message: str) -> None:
        if not self.busy:
            self._say(message)

    def _shortcut(self, key: str) -> None:
        button = self.buttons[key]
        button.flash()
        button.invoke()

    def _set_speed(self, speed: str) -> None:
        self.speed = speed

    def _log(self, line: str, color: str = INK) -> None:
        self._log_lines = (line,) + self._log_lines[: LOG_LIMIT - 1]
        self._log_colors = (color,) + self._log_colors[: LOG_LIMIT - 1]
        self.log_var.set(self._log_lines)
        for index in range(len(self._log_colors)):
            self.log_list.itemconfigure(index, foreground=self._log_colors[index])

    def _log_record(self, record: TurnRecord) -> None:
        when = f"D{record.day} T{record.turn_number}" if record.day else f"#{record.turn_number}"
        family = record.family_id if record.family_id is not None else "-"
        detail = OUTCOME_TEXT.get(record.outcome, record.outcome)
        if record.outcome == TURN_SERVED:
            total = self.rotation_manager.registry.find_family_by_id(record.family_id).total_liters_received
            detail = f"{detail} (now {total} L)"
        self._log(f"{when:<7} {family!s:<8} {detail}", LOG_COLORS.get(record.outcome, INK))
        if record.outcome in (TURN_SERVED, TURN_MISSED, TURN_PAUSED_SHORTAGE):
            self._turns_played += 1

    def _next_manual_turn(self) -> int:
        self._manual_turns += 1
        return self._manual_turns

    def _guarded(self, action) -> None:
        try:
            action()
        except (IndexError, OverflowError, ValueError, RuntimeError) as error:
            self._say(f"Could not complete that action: {error}", "error")
            self.refresh()

    def _show_report(self, title: str, report: SimulationSummary) -> None:
        self.report_var.set(
            f"{title}\n"
            f"Days simulated      {report.days_simulated}\n"
            f"Turns executed      {report.turns_executed}\n"
            f"Turns served        {report.turns_served}\n"
            f"Turns missed        {report.turns_missed}\n"
            f"Shortage pauses     {report.shortage_pauses}\n"
            f"Liters dispensed    {report.total_liters_dispensed} L\n"
            f"Left on Stack       {report.remaining_missed_stack_size}"
        )

    def _describe(self, record: TurnRecord) -> tuple[str, str]:
        if record.outcome == TURN_SERVED:
            total = self.rotation_manager.registry.find_family_by_id(record.family_id).total_liters_received
            return (f"{record.family_id} received {record.liters_dispensed} L (total {total} L) "
                    "and moved to the rear."), "good"
        if record.outcome == TURN_MISSED:
            return f"{record.family_id} was absent and was pushed onto the missed-turn Stack.", "warn"
        if record.outcome == TURN_PAUSED_SHORTAGE:
            return f"Borehole dry: {record.family_id} keeps its place at the front.", "error"
        return record.note or record.outcome, "info"

    def _play_record(self, record: TurnRecord, old_count: int, on_done=None) -> None:
        """Log a turn, update the numbers immediately, and animate what happened to the structures."""
        self._log_record(record)
        self._update_stats()
        if record.outcome == TURN_SERVED:
            self._animate_served(record.family_id, on_done)
        elif record.outcome == TURN_MISSED:
            self._animate_missed(record.family_id, old_count, on_done)
        elif record.outcome == TURN_PAUSED_SHORTAGE:
            self._animate_paused(on_done)
        else:
            self._after_animation(on_done)()

    # ================= actions (same numbering as the console menu) =================
    def reset_rotation(self, ask: bool = True) -> None:
        """Start again from zero: fresh registry, queue, Stack, borehole and simulation week."""
        if ask and self.rotation_manager.registry.total_registered() > 0:
            if not messagebox.askyesno(
                "Reset everything",
                "Clear all families, litres, the queue, the missed-turn Stack and the logs?",
                parent=self.root,
            ):
                return
        self._finish_animations()
        self.water_tween.finish()
        if self._pending_job is not None:
            self.root.after_cancel(self._pending_job)
            self._pending_job = None
        slot_liters = self.rotation_manager.slot_liters
        self.rotation_manager = RotationManager(FamilyRegistry(), Borehole(), slot_liters)
        self.simulation = DistributionSimulation(
            self.rotation_manager, self.simulation.days, self.simulation.turns_per_day
        )
        self.busy = False
        self._manual_turns = 0
        self._turns_played = 0
        self._selected_id = None
        self._trace_rank = {}
        self._trace_upto = -1
        self._water_level = WATER_FULL
        self._log_lines = ()
        self._log_colors = ()
        self.log_var.set(())
        self.report_var.set("Run the simulation or a key scenario\nto see its report here.")
        self.refresh()
        self._draw_header()
        self._say("Everything was reset. Press 1 to register the 100 families again.", "good")

    def register_families(self) -> None:
        def action() -> None:
            self._finish_animations()
            registry = self.rotation_manager.registry
            if registry.total_registered() > 0:
                self._say(f"{registry.total_registered()} families already registered; the board shows them all.")
                return
            registry.initialize_default_families(TOTAL_FAMILIES)
            self.rotation_manager.load_families_into_queue()
            self._log(f"Registered {TOTAL_FAMILIES} families", MUTED)
            self._say(f"{TOTAL_FAMILIES} families registered. Click any family tile to see its litres.", "good")
            self._update_stats()
            self._animate_register()

        self._guarded(action)

    def serve_turn(self) -> None:
        self._play_manual_turn(family_present=True)

    def record_missed_turn(self) -> None:
        self._play_manual_turn(family_present=False)

    def _play_manual_turn(self, family_present: bool) -> None:
        def action() -> None:
            if not self._families_loaded():
                return
            self._finish_animations()
            old_count = self.rotation_manager.queue_size()
            record = self.rotation_manager.serve_next_turn(family_present, 0, self._next_manual_turn())
            self._say(*self._describe(record))
            self._play_record(record, old_count)

        self._guarded(action)

    def recover_missed_turn(self) -> None:
        def action() -> None:
            if not self._families_loaded():
                return
            if self.rotation_manager.missed_stack_size() == 0:
                self._say("The missed-turn Stack is empty; nobody to recover.", "warn")
                return
            self._finish_animations()
            old_count = self.rotation_manager.queue_size()
            record = self.rotation_manager.recover_last_missed_family(0, self._next_manual_turn())
            self._log_record(record)
            self._update_stats()
            self._say(f"{record.family_id} popped from the Stack and re-enqueued at the rear.", "good")
            self._animate_recovered(record.family_id, old_count)

        self._guarded(action)

    def toggle_shortage(self) -> None:
        def action() -> None:
            if self.rotation_manager.borehole.is_active():
                self.rotation_manager.handle_water_shortage()
                self._log("Borehole DRY - rotation paused", DRY_COLOR)
                self._say("Borehole is DRY. Turns now pause; queue order and Stack are preserved.", "error")
                self._animate_water(WATER_LOW)
            else:
                self.rotation_manager.resume_after_shortage()
                self._log("Water restored - rotation resumes", INK)
                self._say("Water restored. Rotation resumes from the same front family.", "good")
                self._animate_water(WATER_FULL)
            self._draw_header()
            self._update_buttons()
            if not self.queue_tween.is_running():
                self.render_queue()

        self._guarded(action)

    def trace_cycle(self) -> None:
        if not self._families_loaded():
            return
        self._finish_animations()
        snapshot = self.rotation_manager.get_queue_snapshot()
        size = snapshot.size()
        if size == 0:
            self.render_queue()
            self._say("CircularQueue is empty; recover a family from the Stack first.", "warn")
            return
        self._trace_rank = {snapshot.get(index).family_id: index for index in range(size)}
        self._say(f"Tracing current <- current.next from front ({size} nodes)...")
        self._set_busy(True)

        def frame(t: float) -> None:
            self._trace_upto = min(int(t * size), size - 1)
            current = snapshot.get(self._trace_upto)
            self.render_queue(caption=f"current = {current.family_id}   (node {self._trace_upto + 1} of {size})",
                              highlight_upto=self._trace_upto)
            self.render_board()

        def done() -> None:
            self._trace_upto = -1
            self._trace_rank = {}
            self._set_busy(False)
            front = self.rotation_manager.peek_next_family()
            self._log(f"Full cycle traced: {size} families", MUTED)
            self._say(f"Full cycle traced: visited {size} families; current = front ({front.family_id}) so it stops.",
                      "good")

        duration = self._fixed_delay_ms if self._fixed_delay_ms is not None else 3200
        self.queue_tween.start(duration, frame, self._after_animation(done))

    def run_simulation(self) -> None:
        if not self._families_loaded():
            return
        self._finish_animations()
        if self.simulation.get_turn_log().is_full():
            # A finished week cannot log more turns, so the next run continues the rotation as a new week
            self.simulation = DistributionSimulation(
                self.rotation_manager, self.simulation.days, self.simulation.turns_per_day
            )
        self._log("--- 7-day simulation started ---", MUTED)
        self._say("Simulating 7 days x 3 turns. Press 5 while it runs to see the pause.")
        self._set_busy(True)
        self._simulation_step(1, 1)

    def _simulation_step(self, day: int, turn: int) -> None:
        if self._closed:
            return
        old_count = self.rotation_manager.queue_size()
        try:
            record = self.simulation.run_turn(day, turn)
        except (IndexError, OverflowError, ValueError) as error:
            self._set_busy(False)
            self._say(f"Simulation stopped: {error}", "error")
            return
        message, tone = self._describe(record)
        self._say(f"Day {day}, turn {turn}: {message}", tone)

        if turn < self.simulation.turns_per_day:
            next_day, next_turn = day, turn + 1
        else:
            next_day, next_turn = day + 1, 1

        def continue_run() -> None:
            if next_day > self.simulation.days:
                self._set_busy(False)
                self._show_report("7-DAY SIMULATION (live rotation)", self.simulation.build_summary_report())
                self._log("--- 7-day simulation finished ---", MUTED)
                self._say("7-day simulation finished. See the report and the Families tab on the right.", "good")
                return
            self._schedule(self._durations()[1], lambda: self._simulation_step(next_day, next_turn))

        self._play_record(record, old_count, continue_run)

    def run_normal_scenario(self) -> None:
        self._guarded(lambda: self._run_scenario("SCENARIO 1: normal week", run_scenario_normal_cycle))

    def run_shortage_scenario(self) -> None:
        self._guarded(lambda: self._run_scenario("SCENARIO 2: shortage day 4", run_scenario_water_shortage))

    def _run_scenario(self, title: str, scenario) -> None:
        self._show_report(title, scenario())
        self._log(f"{title} - finished", MUTED)
        self._say(f"{title} ran on its own fresh 100-family rotation; the live queue is unchanged.", "good")

    # ================= scheduling =================
    def _set_busy(self, busy: bool) -> None:
        self.busy = busy
        self._update_buttons()

    def _schedule(self, delay_ms: int, callback) -> None:
        def run() -> None:
            self._pending_job = None
            callback()

        self._pending_job = self.root.after(delay_ms, run)

    def close(self) -> None:
        self._closed = True
        for job in (self._pending_job, self._ambient_job):
            if job is not None:
                self.root.after_cancel(job)
        self._pending_job = None
        self._ambient_job = None
        for tween in (self.queue_tween, self.stack_tween, self.water_tween, self.stats_tween):
            tween.cancel()
        for button in self.buttons.values():
            button.cancel_animations()
        self.root.destroy()


def place_on_screen(root: tk.Tk) -> None:
    """Centre the window, keeping its top edge visible on small (e.g. 1366x768) screens."""
    root.update_idletasks()
    width, height = root.winfo_reqwidth(), root.winfo_reqheight()
    # Leave room for the title bar and the Windows taskbar
    x = max((root.winfo_screenwidth() - width) // 2, 0)
    y = max((root.winfo_screenheight() - height - 80) // 2, 0)
    root.geometry(f"+{x}+{y}")


def launch_window(rotation_manager: RotationManager, simulation: DistributionSimulation) -> None:
    root = tk.Tk()
    RotationWindow(root, rotation_manager, simulation)
    place_on_screen(root)
    root.mainloop()
