"""Scenario 1: Normal 7-day rotation cycle with missed turns stacked."""

from __future__ import annotations

from src.models.records import SimulationSummary


def run_scenario_normal_cycle() -> SimulationSummary:
    """Simulate a baseline 7-day (3 turns/day) cycle across 100 families.

    Expected scenario flow:
        1. Register 100 families into FixedArray and load into CircularQueue.
        2. Run 7 days x 3 turns per day, dispensing 20L slots and rotating pointers.
        3. Simulate selected families missing their turn (pushed onto missed Stack).
        4. Trace a full circular queue cycle and return the scenario summary.
    """
    raise NotImplementedError("TODO: Implement Scenario 1 (normal 7-day rotation + missed turns).")
