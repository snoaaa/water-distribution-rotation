"""Console menu input validation, dispatch, and application wiring tests."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src.app import create_application, main
from src.cli.menu import ConsoleMenu
from src.config import BOREHOLE_ACTIVE, BOREHOLE_DRY, FAMILY_SERVED


def _run_choice(menu: ConsoleMenu, choice: str) -> tuple[bool, str]:
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        keep_running = menu.handle_choice(choice)
    return keep_running, buffer.getvalue()


def _loaded_menu() -> ConsoleMenu:
    menu = create_application()
    _run_choice(menu, "1")
    return menu


class TestConsoleMenuInput(unittest.TestCase):
    def test_read_choice_strips_and_skips_blank_input(self) -> None:
        menu = create_application()
        with patch("builtins.input", side_effect=["", "   ", " 3 "]), redirect_stdout(io.StringIO()):
            self.assertEqual(menu.read_choice(), "3")

    def test_read_choice_treats_end_of_input_as_exit(self) -> None:
        menu = create_application()
        with patch("builtins.input", side_effect=EOFError), redirect_stdout(io.StringIO()):
            self.assertEqual(menu.read_choice(), "0")

    def test_invalid_choice_keeps_menu_running(self) -> None:
        menu = create_application()
        for choice in ("abc", "10", "-1"):
            keep_running, output = _run_choice(menu, choice)
            self.assertTrue(keep_running)
            self.assertIn("not a valid option", output)

    def test_exit_choice_stops_menu(self) -> None:
        keep_running, output = _run_choice(create_application(), "0")
        self.assertFalse(keep_running)
        self.assertIn("Goodbye", output)

    def test_run_loop_reprompts_until_exit(self) -> None:
        menu = create_application()
        buffer = io.StringIO()
        with patch("builtins.input", side_effect=["x", "1", "2", "0"]), redirect_stdout(buffer):
            menu.run()

        self.assertFalse(menu.running)
        self.assertIn("not a valid option", buffer.getvalue())
        self.assertEqual(menu.rotation_manager.registry.total_registered(), 100)
        self.assertEqual(menu.rotation_manager.peek_next_family().family_id, "FAM-002")


class TestConsoleMenuDispatch(unittest.TestCase):
    def test_actions_before_initialization_ask_for_option_one(self) -> None:
        menu = create_application()
        for choice in ("2", "3", "4", "6", "7"):
            keep_running, output = _run_choice(menu, choice)
            self.assertTrue(keep_running)
            self.assertIn("Choose option 1 first", output)
        self.assertEqual(menu.rotation_manager.queue_size(), 0)

    def test_option_one_initializes_once_then_views(self) -> None:
        menu = create_application()
        _, first_output = _run_choice(menu, "1")
        _, second_output = _run_choice(menu, "1")

        self.assertIn("100 families registered", first_output)
        self.assertNotIn("100 families registered", second_output)
        self.assertIn("FAM-100", second_output)
        self.assertEqual(menu.rotation_manager.queue_size(), 100)

    def test_serve_turn_gives_front_family_20_liters(self) -> None:
        menu = _loaded_menu()
        _, output = _run_choice(menu, "2")
        first_family = menu.rotation_manager.registry.get_family_by_index(0)

        self.assertIn("SERVED", output)
        self.assertEqual(first_family.total_liters_received, 20)
        self.assertEqual(first_family.status, FAMILY_SERVED)
        self.assertEqual(menu.rotation_manager.peek_next_family().family_id, "FAM-002")

    def test_missed_turn_then_recovery_moves_family_through_stack(self) -> None:
        menu = _loaded_menu()
        _run_choice(menu, "3")
        self.assertEqual(menu.rotation_manager.missed_stack_size(), 1)
        self.assertEqual(menu.rotation_manager.queue_size(), 99)

        _, output = _run_choice(menu, "4")
        rear_family = menu.rotation_manager.get_queue_snapshot().get(99)
        self.assertIn("RECOVERED", output)
        self.assertEqual(menu.rotation_manager.missed_stack_size(), 0)
        self.assertEqual(rear_family.family_id, "FAM-001")

    def test_recover_with_empty_stack_reports_cleanly(self) -> None:
        keep_running, output = _run_choice(_loaded_menu(), "4")
        self.assertTrue(keep_running)
        self.assertIn("Stack is empty", output)

    def test_shortage_toggle_pauses_and_resumes_same_family(self) -> None:
        menu = _loaded_menu()
        borehole = menu.rotation_manager.borehole

        _run_choice(menu, "5")
        self.assertEqual(borehole.state, BOREHOLE_DRY)
        _, output = _run_choice(menu, "2")
        self.assertIn("PAUSED_SHORTAGE", output)
        self.assertEqual(menu.rotation_manager.peek_next_family().family_id, "FAM-001")

        _run_choice(menu, "5")
        self.assertEqual(borehole.state, BOREHOLE_ACTIVE)
        _run_choice(menu, "2")
        self.assertEqual(menu.rotation_manager.peek_next_family().family_id, "FAM-002")

    def test_trace_cycle_shows_closed_queue_and_stack(self) -> None:
        menu = _loaded_menu()
        _run_choice(menu, "3")
        _, output = _run_choice(menu, "6")

        self.assertIn("front = FAM-002 | rear = FAM-100 | rear.next = FAM-002", output)
        self.assertIn("Missed-turn Stack (top -> bottom), size 1", output)

    def test_simulation_runs_21_turns_and_can_run_another_week(self) -> None:
        menu = _loaded_menu()
        _, output = _run_choice(menu, "7")
        self.assertIn("Day 7 Turn 3", output)
        self.assertIn("420 L", output)
        self.assertEqual(menu.rotation_manager.peek_next_family().family_id, "FAM-022")

        keep_running, _ = _run_choice(menu, "7")
        self.assertTrue(keep_running)
        self.assertEqual(menu.rotation_manager.peek_next_family().family_id, "FAM-043")

    def test_key_scenarios_print_reports(self) -> None:
        menu = create_application()
        _, normal_output = _run_choice(menu, "8")
        _, shortage_output = _run_choice(menu, "9")

        self.assertIn("360 L", normal_output)
        self.assertIn("340 L", shortage_output)


class TestApplicationWiring(unittest.TestCase):
    def test_create_application_returns_ready_menu(self) -> None:
        menu = create_application()
        self.assertIsInstance(menu, ConsoleMenu)
        self.assertIs(menu.simulation.rotation_manager, menu.rotation_manager)
        self.assertTrue(menu.rotation_manager.borehole.is_active())

    def test_menu_rejects_wrong_dependencies(self) -> None:
        with self.assertRaises(TypeError):
            ConsoleMenu(object(), object())

    def test_main_exits_cleanly_on_keyboard_interrupt(self) -> None:
        buffer = io.StringIO()
        with patch("builtins.input", side_effect=KeyboardInterrupt), redirect_stdout(buffer):
            main(())
        self.assertIn("Interrupted", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
