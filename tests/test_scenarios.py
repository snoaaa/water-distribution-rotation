"""Scenario tests verifying the 7-day rotation and shortage recovery flows."""

from __future__ import annotations

import unittest

from src.scenarios.scenario_normal_cycle import run_scenario_normal_cycle  # noqa: F401
from src.scenarios.scenario_water_shortage import run_scenario_water_shortage  # noqa: F401


@unittest.skip("Skeleton test — implement alongside src/scenarios/")
class TestScenarios(unittest.TestCase):
    """Test cases for the mandatory >= 2 execution scenarios."""

    def test_normal_7_day_cycle_3_turns_per_day(self) -> None:
        """Verify Scenario 1 runs 7 days x 3 turns/day cleanly."""

    def test_water_shortage_pause_and_resume(self) -> None:
        """Verify Scenario 2 pauses when borehole dries and resumes cleanly."""
