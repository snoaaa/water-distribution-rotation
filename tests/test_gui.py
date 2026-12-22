"""GUI layout math, launch dispatch, and window actions (window tests skip without a display)."""

from __future__ import annotations

import io
import time
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src.app import create_services, main
from src.config import BOREHOLE_ACTIVE, BOREHOLE_DRY
from src.gui.animation import blend_color, ease_in_out, ease_out, ease_out_back, lerp
from src.gui.layout import arc_offset, cell_index_at, grid_cell, line_slot

try:
    import tkinter as tk

    from src.gui.window import RotationWindow, litre_fill
except ImportError:
    tk = None


class TestBoardAndLineLayout(unittest.TestCase):
    def test_grid_cell_fills_rows_left_to_right(self) -> None:
        self.assertEqual(grid_cell(0, 10), (0, 0))
        self.assertEqual(grid_cell(9, 10), (0, 9))
        self.assertEqual(grid_cell(10, 10), (1, 0))
        self.assertEqual(grid_cell(99, 10), (9, 9))

    def test_grid_cell_rejects_bad_arguments(self) -> None:
        with self.assertRaises(ValueError):
            grid_cell(-1, 10)
        with self.assertRaises(ValueError):
            grid_cell(True, 10)
        with self.assertRaises(ValueError):
            grid_cell(3, 0)

    def test_cell_index_at_finds_the_tile_under_the_mouse(self) -> None:
        self.assertEqual(cell_index_at(15, 5, (10, 0), (50, 30), 10, 100), 0)
        self.assertEqual(cell_index_at(65, 35, (10, 0), (50, 30), 10, 100), 11)
        self.assertEqual(cell_index_at(5, 5, (10, 0), (50, 30), 10, 100), -1)
        self.assertEqual(cell_index_at(520, 5, (10, 0), (50, 30), 10, 100), -1)
        self.assertEqual(cell_index_at(65, 35, (10, 0), (50, 30), 10, 5), -1)

    def test_long_queue_shows_front_cards_ellipsis_and_rear(self) -> None:
        def slot(index: int, count: int) -> tuple[float, bool]:
            return line_slot(index, count, 6, 100, 60, 480, 540)

        self.assertEqual(slot(0, 100), (100, True))
        self.assertEqual(slot(5, 100), (400, True))
        self.assertEqual(slot(6, 100), (480, False))
        self.assertEqual(slot(99, 100), (540, True))

    def test_short_queue_shows_every_card(self) -> None:
        for index in range(7):
            self.assertEqual(line_slot(index, 7, 6, 100, 60, 480, 540), (100 + 60 * index, True))

    def test_arc_offset_lifts_in_the_middle_only(self) -> None:
        self.assertAlmostEqual(arc_offset(0, 40), 0)
        self.assertAlmostEqual(arc_offset(1, 40), 0)
        self.assertAlmostEqual(arc_offset(0.5, 40), -40)


class TestAnimationHelpers(unittest.TestCase):
    def test_easings_start_at_zero_and_end_at_one(self) -> None:
        for easing in (ease_in_out, ease_out, ease_out_back):
            self.assertAlmostEqual(easing(0), 0)
            self.assertAlmostEqual(easing(1), 1)
            self.assertAlmostEqual(easing(-3), 0)
            self.assertAlmostEqual(easing(7), 1)

    def test_ease_out_back_overshoots_before_settling(self) -> None:
        self.assertGreater(max(ease_out_back(step / 20) for step in range(21)), 1)

    def test_lerp_and_blend_color(self) -> None:
        self.assertEqual(lerp(10, 20, 0.25), 12.5)
        self.assertEqual(blend_color("#000000", "#ffffff", 0), "#000000")
        self.assertEqual(blend_color("#000000", "#ffffff", 1), "#ffffff")
        self.assertEqual(blend_color("#000000", "#ff8800", 0.5), "#804400")


class TestLaunchDispatch(unittest.TestCase):
    def test_no_arguments_runs_console(self) -> None:
        with patch("src.app.run_console") as console, patch("src.app.run_gui") as gui:
            main(())
        console.assert_called_once()
        gui.assert_not_called()

    def test_gui_flag_runs_window(self) -> None:
        with patch("src.app.run_console") as console, patch("src.app.run_gui") as gui:
            main(("--gui",))
        gui.assert_called_once()
        console.assert_not_called()

    def test_unknown_arguments_print_usage(self) -> None:
        buffer = io.StringIO()
        with patch("src.app.run_console") as console, redirect_stdout(buffer):
            main(("--oops",))
        console.assert_not_called()
        self.assertIn("python main.py --gui", buffer.getvalue())


class TestRotationWindow(unittest.TestCase):
    def setUp(self) -> None:
        if tk is None:
            self.skipTest("tkinter is not installed")
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("no display available for tkinter")
        self.root.withdraw()
        manager, simulation = create_services()
        self.window = RotationWindow(self.root, manager, simulation, step_delay_ms=1)
        self.manager = manager

    def tearDown(self) -> None:
        self.window.close()

    def _wait_until_idle(self, timeout: float = 10.0) -> None:
        deadline = time.monotonic() + timeout
        while self.window.busy and time.monotonic() < deadline:
            self.root.update()
        self.assertFalse(self.window.busy, "animation did not finish in time")

    def test_actions_before_registration_ask_for_button_one(self) -> None:
        self.window.serve_turn()
        self.assertIn("Register the 100 families first", self.window.status_var.get())
        self.assertEqual(self.manager.queue_size(), 0)

    def test_register_serve_miss_and_recover(self) -> None:
        self.window.register_families()
        self.assertEqual(self.manager.queue_size(), 100)

        self.window.serve_turn()
        self.window.record_missed_turn()
        self.assertEqual(self.manager.peek_next_family().family_id, "FAM-003")
        self.assertEqual(self.manager.missed_stack_size(), 1)

        self.window.recover_missed_turn()
        self.assertEqual(self.manager.missed_stack_size(), 0)
        self.assertEqual(self.window.stat_vars["liters"], "20 L")
        self.assertIn("re-enqueued at rear", self.window.log_list.get(0))

    def test_board_tiles_and_family_table_show_litres(self) -> None:
        self.window.register_families()
        self.window.serve_turn()
        self.window.serve_turn()
        self.window.serve_turn()
        self.window.queue_tween.finish()

        self.assertEqual(self.window.tile_text(0), ("001", "20 L"))
        self.assertEqual(self.window.tile_text(3), ("004", "0 L"))
        first_row = self.window.family_list.get(0)
        self.assertIn("FAM-001", first_row)
        self.assertIn("20 L", first_row)
        self.assertIn("#98", first_row)
        self.assertIn("now 20 L", self.window.log_list.get(0))

    def test_reset_starts_the_whole_cycle_again(self) -> None:
        self.window.register_families()
        self.window.serve_turn()
        self.window.record_missed_turn()
        self.window.toggle_shortage()
        self.window.reset_rotation(ask=False)

        manager = self.window.rotation_manager
        self.assertEqual(manager.queue_size(), 0)
        self.assertEqual(manager.missed_stack_size(), 0)
        self.assertEqual(manager.borehole.state, BOREHOLE_ACTIVE)
        self.assertFalse(self.window.buttons["5"].latched)
        self.assertEqual(self.window.stat_vars["liters"], "0 L")
        self.assertEqual(self.window.log_list.size(), 0)
        self.assertEqual(self.window.family_list.size(), 0)

        self.window.register_families()
        self.window.serve_turn()
        self.assertEqual(manager.peek_next_family().family_id, "FAM-002")
        self.assertEqual(self.window.stat_vars["liters"], "20 L")

    def test_reset_key_presses_the_reset_button(self) -> None:
        self.assertIn("R", self.window.buttons)
        self.window.buttons["R"].invoke()
        self.assertIn("Everything was reset", self.window.status_var.get())

    def test_ui_font_prefers_aptos_and_falls_back(self) -> None:
        import tkinter.font as tkfont

        from src.gui.widgets import choose_ui_font, ui_font

        family = choose_ui_font(self.root)
        installed = set(tkfont.families(self.root))
        if "Aptos" in installed:
            self.assertEqual(family, "Aptos")
        else:
            self.assertNotEqual(family, "Aptos")
        self.assertEqual(ui_font(10), (family, 10, "normal"))

    def test_tile_colour_deepens_with_litres(self) -> None:
        self.assertEqual(litre_fill(0), "#ffffff")
        self.assertNotEqual(litre_fill(20), litre_fill(60))
        self.assertEqual(litre_fill(500), litre_fill(80))

    def test_selecting_a_family_reports_its_litres(self) -> None:
        self.window.register_families()
        self.window.serve_turn()
        self.window.queue_tween.finish()
        self.window._select_family(0)
        self.assertIn("20 L received", self.window.status_var.get())

    def test_shortage_switch_stays_pressed_while_dry(self) -> None:
        self.window.register_families()
        self.window.toggle_shortage()
        self.assertTrue(self.window.buttons["5"].latched)
        self.window.toggle_shortage()
        self.assertFalse(self.window.buttons["5"].latched)

    def test_shortage_pauses_without_moving_the_queue(self) -> None:
        self.window.register_families()
        self.window.toggle_shortage()
        self.assertEqual(self.manager.borehole.state, BOREHOLE_DRY)

        self.window.serve_turn()
        self.assertEqual(self.manager.peek_next_family().family_id, "FAM-001")

        self.window.toggle_shortage()
        self.assertEqual(self.manager.borehole.state, BOREHOLE_ACTIVE)

    def test_animated_simulation_runs_21_turns(self) -> None:
        self.window.register_families()
        self.window.run_simulation()
        self.assertTrue(self.window.busy)
        self._wait_until_idle()

        self.assertEqual(self.manager.peek_next_family().family_id, "FAM-022")
        self.assertIn("420 L", self.window.report_var.get())
        self.assertEqual(self.window.stat_vars["turns"], "21")

    def test_trace_cycle_returns_to_front(self) -> None:
        self.window.register_families()
        self.window.trace_cycle()
        self._wait_until_idle()
        self.assertIn("visited 100 families", self.window.status_var.get())

    def test_trace_cycle_on_empty_queue_warns_without_crashing(self) -> None:
        self.window.register_families()
        for _ in range(self.window.rotation_manager.queue_size()):
            self.window.rotation_manager.serve_next_turn(family_present=False)
        self.window.trace_cycle()
        self._wait_until_idle()
        self.assertIn("empty", self.window.status_var.get().lower())

    def test_buttons_lock_during_simulation_except_shortage(self) -> None:
        self.window.register_families()
        self.window.run_simulation()
        self.assertFalse(self.window.buttons["2"].enabled)
        self.assertTrue(self.window.buttons["5"].enabled)

        self.window.toggle_shortage()
        self._wait_until_idle()
        self.assertGreater(self.window.simulation.build_summary_report().shortage_pauses, 0)
        self.assertTrue(self.window.buttons["2"].enabled)

    def test_keyboard_shortcut_triggers_button(self) -> None:
        self.window.register_families()
        self.window.buttons["2"].invoke()
        self.assertEqual(self.manager.peek_next_family().family_id, "FAM-002")

    def test_disabled_button_ignores_invoke(self) -> None:
        self.window.register_families()
        self.window.buttons["2"].set_enabled(False)
        self.window.buttons["2"].invoke()
        self.assertEqual(self.manager.peek_next_family().family_id, "FAM-001")

    def test_speed_picker_changes_speed_and_ignores_outside_clicks(self) -> None:
        self.window.speed_control.select("Fast")
        self.assertEqual(self.window.speed, "Fast")

        outside_event = type("Event", (), {"x": -15, "y": 10})()
        self.window.speed_control._click(outside_event)
        self.assertEqual(self.window.speed, "Fast")

        with self.assertRaises(ValueError):
            self.window.speed_control.select("Warp")

    def test_key_scenarios_fill_the_report(self) -> None:
        self.window.run_normal_scenario()
        self.assertIn("360 L", self.window.report_var.get())
        self.window.run_shortage_scenario()
        self.assertIn("340 L", self.window.report_var.get())
        self.assertEqual(self.manager.queue_size(), 0)


if __name__ == "__main__":
    unittest.main()
