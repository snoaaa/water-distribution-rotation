"""Multi-day water distribution simulation runner (7 days x 3 turns per day)."""

from __future__ import annotations

from src.config import (
    SIMULATION_DAYS,
    TURN_MISSED,
    TURN_PAUSED_SHORTAGE,
    TURN_SERVED,
    TURNS_PER_DAY,
)
from src.models.records import SimulationSummary, TurnRecord
from src.services.rotation_manager import RotationManager
from src.structures.array import FixedArray


def _validate_positive_int(name: str, value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer.")
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero.")
    return value


class DistributionSimulation:
    """Drives the Project 3 simulation scope (7 days, 3 turns per day)."""

    def __init__(
        self,
        rotation_manager: RotationManager,
        days: int = SIMULATION_DAYS,
        turns_per_day: int = TURNS_PER_DAY,
    ) -> None:
        if not isinstance(rotation_manager, RotationManager):
            raise TypeError("rotation_manager must be a RotationManager instance.")
        self.rotation_manager: RotationManager = rotation_manager
        self.days: int = _validate_positive_int("days", days)
        self.turns_per_day: int = _validate_positive_int("turns_per_day", turns_per_day)
        self._turn_log: FixedArray = FixedArray(self.days * self.turns_per_day)

    def run_turn(self, day: int, turn_number: int, family_present: bool = True) -> TurnRecord:
        """Execute one scheduled turn and log its TurnRecord."""
        if _validate_positive_int("day", day) > self.days:
            raise ValueError(f"day must be between 1 and {self.days}.")
        if _validate_positive_int("turn_number", turn_number) > self.turns_per_day:
            raise ValueError(f"turn_number must be between 1 and {self.turns_per_day}.")
        # Check before serving so a rejected turn never moves the queue
        if self._turn_log.is_full():
            raise OverflowError("All scheduled turns have already been executed.")

        record = self.rotation_manager.serve_next_turn(family_present, day, turn_number)
        self._turn_log.add(record)
        return record

    def run_day(self, day: int) -> FixedArray:
        """Run every turn of `day` with all families present."""
        day_records = FixedArray(self.turns_per_day)
        for turn_number in range(1, self.turns_per_day + 1):
            day_records.add(self.run_turn(day, turn_number))
        return day_records

    def run_full_simulation(self) -> SimulationSummary:
        for day in range(1, self.days + 1):
            self.run_day(day)
        return self.build_summary_report()

    def build_summary_report(self) -> SimulationSummary:
        """Tally totals straight from the logged TurnRecords."""
        last_day = 0
        total_liters = 0
        served = 0
        missed = 0
        pauses = 0
        for index in range(self._turn_log.size()):
            record = self._turn_log.get(index)
            if record.day > last_day:
                last_day = record.day
            total_liters += record.liters_dispensed
            if record.outcome == TURN_SERVED:
                served += 1
            elif record.outcome == TURN_MISSED:
                missed += 1
            elif record.outcome == TURN_PAUSED_SHORTAGE:
                pauses += 1

        return SimulationSummary(
            days_simulated=last_day,
            turns_executed=self._turn_log.size(),
            total_liters_dispensed=total_liters,
            turns_served=served,
            turns_missed=missed,
            shortage_pauses=pauses,
            remaining_missed_stack_size=self.rotation_manager.missed_stack_size(),
        )

    def get_turn_log(self) -> FixedArray:
        return self._turn_log
