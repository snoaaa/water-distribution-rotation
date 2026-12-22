"""Scenario tests verifying the 7-day rotation and shortage recovery flows."""

from __future__ import annotations

import unittest

from src.models.records import SimulationSummary
from src.scenarios.scenario_normal_cycle import run_scenario_normal_cycle
from src.scenarios.scenario_water_shortage import run_scenario_water_shortage


class TestScenarios(unittest.TestCase):
    def test_normal_7_day_cycle_3_turns_per_day(self) -> None:
        summary = run_scenario_normal_cycle()

        self.assertIsInstance(summary, SimulationSummary)
        self.assertEqual(summary.days_simulated, 7)
        self.assertEqual(summary.turns_executed, 21)
        self.assertEqual(summary.turns_served, 18)
        self.assertEqual(summary.turns_missed, 3)
        self.assertEqual(summary.total_liters_dispensed, 360)
        self.assertEqual(summary.shortage_pauses, 0)
        self.assertEqual(summary.remaining_missed_stack_size, 2)

    def test_water_shortage_pause_and_resume(self) -> None:
        summary = run_scenario_water_shortage()

        self.assertIsInstance(summary, SimulationSummary)
        self.assertEqual(summary.days_simulated, 7)
        self.assertEqual(summary.turns_executed, 21)
        self.assertEqual(summary.turns_served, 17)
        self.assertEqual(summary.turns_missed, 1)
        self.assertEqual(summary.shortage_pauses, 3)
        self.assertEqual(summary.total_liters_dispensed, 340)
        self.assertEqual(summary.remaining_missed_stack_size, 1)

    def test_scenarios_are_deterministic(self) -> None:
        first = run_scenario_normal_cycle()
        second = run_scenario_normal_cycle()
        self.assertEqual(repr(first), repr(second))

        first = run_scenario_water_shortage()
        second = run_scenario_water_shortage()
        self.assertEqual(repr(first), repr(second))
