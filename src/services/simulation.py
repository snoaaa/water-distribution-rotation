"""Multi-day water distribution simulation runner (7 days x 3 turns per day)."""

from __future__ import annotations

from src.config import SIMULATION_DAYS, TURNS_PER_DAY
from src.models.records import SimulationSummary, TurnRecord
from src.services.rotation_manager import RotationManager
from src.structures.array import FixedArray


class DistributionSimulation:
    """Drives the Project 3 simulation scope (7 days, 3 turns per day)."""

    def __init__(
        self,
        rotation_manager: RotationManager,
        days: int = SIMULATION_DAYS,
        turns_per_day: int = TURNS_PER_DAY,
    ) -> None:
        """Configure simulation horizon and bind the RotationManager."""
        raise NotImplementedError("TODO: Store rotation_manager, days, turns_per_day, and trace log.")

    def run_turn(self, day: int, turn_number: int, family_present: bool = True) -> TurnRecord:
        """Execute one scheduled distribution turn and capture a TurnRecord."""
        raise NotImplementedError("TODO: Execute turn via RotationManager and record TurnRecord.")

    def run_day(self, day: int) -> FixedArray:
        """Execute all scheduled turns for a single day (default 3 turns)."""
        raise NotImplementedError("TODO: Loop 1..turns_per_day and return FixedArray of TurnRecords.")

    def run_full_simulation(self) -> SimulationSummary:
        """Execute the full simulation (default 7 days x 3 turns/day = 21 turns)."""
        raise NotImplementedError("TODO: Run days 1..days and return final SimulationSummary.")

    def build_summary_report(self) -> SimulationSummary:
        """Compile totals (liters distributed, turns served, missed turns, shortage pauses)."""
        raise NotImplementedError("TODO: Summarize simulation counters without built-in sort().")
