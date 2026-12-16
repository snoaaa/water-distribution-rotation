"""Core water distribution rotation service.

Coordinates:
- CircularQueue (active rotation of families via linked pointers)
- Stack (LIFO record of missed turns)
- FamilyRegistry (FixedArray of 100 families)
- Borehole (water availability and pause/resume on shortage)
"""

from __future__ import annotations

from src.config import WATER_SLOT_LITERS
from src.models.borehole import Borehole
from src.models.family import Family
from src.models.records import TurnRecord
from src.services.family_registry import FamilyRegistry
from src.structures.array import FixedArray
from src.structures.circular_queue import CircularQueue
from src.structures.stack import Stack


class RotationManager:
    """Orchestrates fair 20L water turns, missed-turn stacking, and shortage pauses."""

    def __init__(
        self,
        registry: FamilyRegistry,
        borehole: Borehole,
        slot_liters: int = WATER_SLOT_LITERS,
    ) -> None:
        """Bind registry, borehole, and initialize empty CircularQueue and Stack."""
        raise NotImplementedError(
            "TODO: Store dependencies and create empty CircularQueue and missed-turn Stack."
        )

    def load_families_into_queue(self) -> None:
        """Enqueue all registered families from FixedArray into the CircularQueue."""
        raise NotImplementedError("TODO: Iterate FixedArray by index and enqueue each Family.")

    def peek_next_family(self) -> Family | None:
        """Return the family currently at the front of the CircularQueue without moving pointers."""
        raise NotImplementedError("TODO: Peek front of CircularQueue (or None if empty).")

    def serve_next_turn(
        self,
        family_present: bool = True,
        day: int = 0,
        turn_number: int = 0,
    ) -> TurnRecord:
        """Execute a single family turn at the borehole.

        Expected behavior:
            - If borehole is dry/paused: do NOT advance queue; return paused TurnRecord.
            - If `family_present` is True: dispense 20L slot, record served, and rotate
              the family from front to rear of the CircularQueue using pointers.
            - If `family_present` is False: dequeue front family, record missed,
              and push the family onto the missed-turn Stack.
        """
        raise NotImplementedError("TODO: Implement turn rotation, missed-turn stack push, and pause guard.")

    def handle_water_shortage(self) -> None:
        """Trigger borehole dry state and pause the rotation queue."""
        raise NotImplementedError("TODO: Call borehole.trigger_shortage() and record event.")

    def resume_after_shortage(self) -> None:
        """Restore borehole water and resume rotation from the preserved front pointer."""
        raise NotImplementedError("TODO: Call borehole.restore_water() and resume rotation.")

    def recover_last_missed_family(self) -> TurnRecord:
        """Pop the top family from the missed-turn Stack for re-entry or catch-up handling.

        Note:
            Policy choice (team decision): either re-enqueue at rear of CircularQueue
            or serve catch-up slot depending on agreed village fairness policy.
        """
        raise NotImplementedError("TODO: Pop from missed Stack and handle return to rotation.")

    def get_queue_snapshot(self) -> FixedArray:
        """Return a full-cycle traversal snapshot of the CircularQueue."""
        raise NotImplementedError("TODO: Delegate to CircularQueue.traverse_full_cycle().")

    def get_missed_stack_snapshot(self) -> FixedArray:
        """Return a top-to-bottom snapshot of the missed-turn Stack."""
        raise NotImplementedError("TODO: Delegate to Stack.traverse_top_to_bottom().")
