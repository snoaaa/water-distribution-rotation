"""Scenario 2: Water shortage / borehole dries up mid-rotation."""

from __future__ import annotations

from src.models.records import SimulationSummary


def run_scenario_water_shortage() -> SimulationSummary:
    """Simulate borehole drying mid-cycle, pausing the queue, and resuming cleanly.

    Expected scenario flow:
        1. Start normal turns with active borehole and 100 queued families.
        2. Trigger water shortage (borehole dries -> queue pauses).
        3. Attempt turns while paused and verify front/rear pointers stay unchanged.
        4. Restore borehole water and verify rotation resumes from the exact paused family.
    """
    raise NotImplementedError("TODO: Implement Scenario 2 (borehole shortage pause & resume).")
