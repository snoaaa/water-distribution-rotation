"""Unit tests for the 7-day x 3-turn DistributionSimulation."""

from __future__ import annotations

import unittest

from src.config import TURN_PAUSED_SHORTAGE, TURN_SERVED
from src.models.borehole import Borehole
from src.services.family_registry import FamilyRegistry
from src.services.rotation_manager import RotationManager
from src.services.simulation import DistributionSimulation


def _build_simulation(days: int = 7, turns_per_day: int = 3) -> DistributionSimulation:
    registry = FamilyRegistry()
    registry.initialize_default_families()
    manager = RotationManager(registry, Borehole())
    manager.load_families_into_queue()
    return DistributionSimulation(manager, days, turns_per_day)


class TestDistributionSimulation(unittest.TestCase):
    def test_default_simulation_runs_21_turns(self) -> None:
        simulation = _build_simulation()

        summary = simulation.run_full_simulation()

        self.assertEqual(summary.days_simulated, 7)
        self.assertEqual(summary.turns_executed, 21)
        self.assertEqual(summary.turns_served, 21)
        self.assertEqual(summary.total_liters_dispensed, 420)
        self.assertEqual(summary.turns_missed, 0)
        self.assertEqual(summary.shortage_pauses, 0)
        self.assertTrue(simulation.get_turn_log().is_full())
        self.assertEqual(simulation.rotation_manager.peek_next_family().family_id, "FAM-022")

    def test_run_day_returns_that_days_records(self) -> None:
        simulation = _build_simulation()

        day_records = simulation.run_day(1)

        self.assertEqual(day_records.size(), 3)
        for index in range(day_records.size()):
            record = day_records.get(index)
            self.assertEqual(record.day, 1)
            self.assertEqual(record.turn_number, index + 1)
            self.assertEqual(record.outcome, TURN_SERVED)

    def test_summary_matches_log_with_missed_turns_and_pauses(self) -> None:
        simulation = _build_simulation(days=2, turns_per_day=3)
        manager = simulation.rotation_manager

        simulation.run_turn(1, 1)
        simulation.run_turn(1, 2, family_present=False)
        simulation.run_turn(1, 3)
        manager.handle_water_shortage()
        paused = simulation.run_turn(2, 1)
        manager.resume_after_shortage()
        simulation.run_turn(2, 2)
        simulation.run_turn(2, 3, family_present=False)

        summary = simulation.build_summary_report()

        self.assertEqual(paused.outcome, TURN_PAUSED_SHORTAGE)
        self.assertEqual(summary.days_simulated, 2)
        self.assertEqual(summary.turns_executed, 6)
        self.assertEqual(summary.turns_served, 3)
        self.assertEqual(summary.turns_missed, 2)
        self.assertEqual(summary.shortage_pauses, 1)
        self.assertEqual(summary.total_liters_dispensed, 60)
        self.assertEqual(summary.remaining_missed_stack_size, 2)

    def test_log_is_capped_at_scheduled_turns(self) -> None:
        simulation = _build_simulation(days=1, turns_per_day=2)
        simulation.run_day(1)
        next_family = simulation.rotation_manager.peek_next_family()

        with self.assertRaises(OverflowError):
            simulation.run_turn(1, 1)
        self.assertIs(simulation.rotation_manager.peek_next_family(), next_family)

    def test_invalid_arguments(self) -> None:
        simulation = _build_simulation()
        manager = simulation.rotation_manager

        with self.assertRaises(ValueError):
            DistributionSimulation(manager, days=0)
        with self.assertRaises(ValueError):
            DistributionSimulation(manager, turns_per_day=0)
        with self.assertRaises(TypeError):
            DistributionSimulation("manager")
        with self.assertRaises(ValueError):
            simulation.run_turn(8, 1)
        with self.assertRaises(ValueError):
            simulation.run_turn(1, 4)
        with self.assertRaises(ValueError):
            simulation.run_turn(0, 1)
