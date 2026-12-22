"""Scenario 2: Water shortage / borehole dries up mid-rotation."""

from __future__ import annotations

from src.config import TURN_PAUSED_SHORTAGE, TURN_SERVED
from src.models.records import SimulationSummary
from src.scenarios.scenario_setup import build_default_simulation, queue_rear_family_id

SHORTAGE_DAY = 4
ABSENT_DAY = 2
ABSENT_TURN = 3


def run_scenario_water_shortage() -> SimulationSummary:
    """Dry the borehole for all of day 4, then resume on day 5 from the paused family.

    One family misses its turn on day 2 so the missed stack is also shown to survive
    the shortage. Raises RuntimeError if the pause moves the queue or the stack, or if
    the first served family after recovery is not the one that was paused.
    """
    simulation = build_default_simulation()
    manager = simulation.rotation_manager

    for day in range(1, SHORTAGE_DAY):
        for turn_number in range(1, simulation.turns_per_day + 1):
            is_present = not (day == ABSENT_DAY and turn_number == ABSENT_TURN)
            simulation.run_turn(day, turn_number, is_present)

    paused_family = manager.peek_next_family()
    rear_before = queue_rear_family_id(manager)
    missed_before = manager.missed_stack_size()

    manager.handle_water_shortage()
    for turn_number in range(1, simulation.turns_per_day + 1):
        record = simulation.run_turn(SHORTAGE_DAY, turn_number)
        if record.outcome != TURN_PAUSED_SHORTAGE:
            raise RuntimeError("Turn was not paused while the borehole was dry.")
        if manager.peek_next_family() is not paused_family:
            raise RuntimeError("Queue front moved during the shortage.")
        if queue_rear_family_id(manager) != rear_before:
            raise RuntimeError("Queue rear moved during the shortage.")
        if manager.missed_stack_size() != missed_before:
            raise RuntimeError("Missed-turn stack changed during the shortage.")

    manager.resume_after_shortage()
    first_after_resume = simulation.run_turn(SHORTAGE_DAY + 1, 1)
    if (
        first_after_resume.outcome != TURN_SERVED
        or first_after_resume.family_id != paused_family.family_id
    ):
        raise RuntimeError("Rotation did not resume from the paused family.")

    for turn_number in range(2, simulation.turns_per_day + 1):
        simulation.run_turn(SHORTAGE_DAY + 1, turn_number)
    for day in range(SHORTAGE_DAY + 2, simulation.days + 1):
        simulation.run_day(day)

    return simulation.build_summary_report()
