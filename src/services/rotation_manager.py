"""Core water distribution rotation service.

Coordinates:
- CircularQueue (active rotation of families via linked pointers)
- Stack (LIFO record of missed turns)
- FamilyRegistry (FixedArray of 100 families)
- Borehole (water availability and pause/resume on shortage)
"""

from __future__ import annotations

from src.config import (
    TURN_EMPTY_QUEUE,
    TURN_MISSED,
    TURN_PAUSED_SHORTAGE,
    TURN_RECOVERED,
    TURN_SERVED,
    WATER_SLOT_LITERS,
)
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
        if not isinstance(registry, FamilyRegistry):
            raise TypeError("registry must be a FamilyRegistry instance.")
        if not isinstance(borehole, Borehole):
            raise TypeError("borehole must be a Borehole instance.")
        if isinstance(slot_liters, bool) or not isinstance(slot_liters, int):
            raise TypeError("slot_liters must be an integer.")
        if slot_liters <= 0:
            raise ValueError("slot_liters must be greater than zero.")

        self.registry: FamilyRegistry = registry
        self.borehole: Borehole = borehole
        self.slot_liters: int = slot_liters
        self._queue: CircularQueue = CircularQueue()
        self._missed_stack: Stack = Stack()

    def load_families_into_queue(self) -> None:
        """Enqueue every registered family in registry order."""
        if not self._queue.is_empty():
            raise ValueError("Families are already loaded into the rotation queue.")
        for index in range(self.registry.total_registered()):
            self._queue.enqueue(self.registry.get_family_by_index(index))

    def peek_next_family(self) -> Family | None:
        if self._queue.is_empty():
            return None
        return self._queue.peek_front()

    def serve_next_turn(
        self,
        family_present: bool = True,
        day: int = 0,
        turn_number: int = 0,
    ) -> TurnRecord:
        """Serve, miss, or pause the front family's turn.

        A dry borehole leaves the queue and missed stack untouched so rotation
        resumes from the same family once water returns.
        """
        if self._queue.is_empty():
            return self._record(day, turn_number, None, TURN_EMPTY_QUEUE, 0, "No families queued.")

        front_family = self._queue.peek_front()
        if not self.borehole.is_active():
            return self._record(
                day,
                turn_number,
                front_family.family_id,
                TURN_PAUSED_SHORTAGE,
                0,
                "Borehole dry; rotation paused.",
            )

        if family_present:
            liters = self.borehole.dispense_slot(self.slot_liters)
            front_family.record_served(liters)
            self._queue.rotate_front_to_rear()
            return self._record(day, turn_number, front_family.family_id, TURN_SERVED, liters)

        self._queue.dequeue()
        front_family.record_missed()
        self._missed_stack.push(front_family)
        return self._record(day, turn_number, front_family.family_id, TURN_MISSED, 0)

    def handle_water_shortage(self) -> None:
        self.borehole.trigger_shortage()

    def resume_after_shortage(self) -> None:
        self.borehole.restore_water()

    def recover_last_missed_family(self, day: int = 0, turn_number: int = 0) -> TurnRecord:
        """Pop the latest missed family and re-enqueue it at the rear of the rotation.

        Policy: a recovered family rejoins the line at the back rather than jumping
        ahead, so families still waiting keep their place.
        """
        if self._missed_stack.is_empty():
            raise IndexError("No missed families to recover.")
        family = self._missed_stack.pop()
        self._queue.enqueue(family)
        return self._record(
            day,
            turn_number,
            family.family_id,
            TURN_RECOVERED,
            0,
            "Re-enqueued at rear of rotation.",
        )

    def get_queue_snapshot(self) -> FixedArray:
        return self._queue.traverse_full_cycle()

    def get_missed_stack_snapshot(self) -> FixedArray:
        return self._missed_stack.traverse_top_to_bottom()

    def queue_size(self) -> int:
        return self._queue.size()

    def missed_stack_size(self) -> int:
        return self._missed_stack.size()

    def _record(
        self,
        day: int,
        turn_number: int,
        family_id: int | str | None,
        outcome: str,
        liters: int,
        note: str = "",
    ) -> TurnRecord:
        return TurnRecord(day, turn_number, family_id, outcome, liters, self.borehole.state, note)
