"""Scenario 1: Normal 7-day rotation cycle with missed turns stacked."""

from __future__ import annotations

from src.models.records import SimulationSummary
from src.scenarios.scenario_setup import build_default_simulation

RECOVERY_DAY = 6


def _is_absent(day: int, turn_number: int) -> bool:
    """Fixed absences so the scenario is deterministic: day 2 turn 2, day 4 turn 3, day 5 turn 1."""
    return (
        (day == 2 and turn_number == 2)
        or (day == 4 and turn_number == 3)
        or (day == 5 and turn_number == 1)
    )


def run_scenario_normal_cycle() -> SimulationSummary:
    """Run 7 days x 3 turns across 100 families with three missed turns and one recovery.

    The most recent missed family is recovered to the rear of the rotation at the
    start of day 6. Raises RuntimeError if the full-cycle traversal disagrees with
    the queue size.
    """
    simulation = build_default_simulation()
    manager = simulation.rotation_manager

    for day in range(1, simulation.days + 1):
        if day == RECOVERY_DAY:
            manager.recover_last_missed_family(day, 0)
        for turn_number in range(1, simulation.turns_per_day + 1):
            simulation.run_turn(day, turn_number, not _is_absent(day, turn_number))

    cycle = manager.get_queue_snapshot()
    if cycle.size() != manager.queue_size():
        raise RuntimeError("Full-cycle traversal did not visit every queued family once.")

    return simulation.build_summary_report()
