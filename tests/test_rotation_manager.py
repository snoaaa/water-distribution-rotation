"""Unit tests for RotationManager, FamilyRegistry, and Borehole shortage handling."""

from __future__ import annotations

import unittest

from src.config import (
    BOREHOLE_DRY,
    FAMILY_MISSED,
    TURN_EMPTY_QUEUE,
    TURN_MISSED,
    TURN_PAUSED_SHORTAGE,
    TURN_RECOVERED,
    TURN_SERVED,
)
from src.models.borehole import Borehole
from src.services.family_registry import FamilyRegistry
from src.services.rotation_manager import RotationManager


def _build_manager(family_count: int = 100) -> RotationManager:
    registry = FamilyRegistry()
    registry.initialize_default_families(family_count)
    manager = RotationManager(registry, Borehole())
    manager.load_families_into_queue()
    return manager


class TestRotationManager(unittest.TestCase):
    def test_load_100_families_into_circular_queue(self) -> None:
        manager = _build_manager()
        snapshot = manager.get_queue_snapshot()

        self.assertEqual(manager.queue_size(), 100)
        self.assertEqual(snapshot.get(0).family_id, "FAM-001")
        self.assertEqual(snapshot.get(99).family_id, "FAM-100")
        self.assertIs(manager._queue._rear.next, manager._queue._front)
        with self.assertRaises(ValueError):
            manager.load_families_into_queue()

    def test_serve_turn_dispenses_20l_and_rotates_family(self) -> None:
        manager = _build_manager()
        first = manager.peek_next_family()

        record = manager.serve_next_turn(True, day=1, turn_number=1)

        self.assertEqual(record.outcome, TURN_SERVED)
        self.assertEqual(record.liters_dispensed, 20)
        self.assertEqual(record.family_id, "FAM-001")
        self.assertEqual(first.total_liters_received, 20)
        self.assertEqual(first.turns_served, 1)
        self.assertIs(manager._queue._rear.data, first)
        self.assertEqual(manager.peek_next_family().family_id, "FAM-002")
        self.assertEqual(manager.queue_size(), 100)

    def test_missed_turn_pushes_family_to_stack(self) -> None:
        manager = _build_manager()

        record = manager.serve_next_turn(False, day=1, turn_number=1)
        manager.serve_next_turn(False, day=1, turn_number=2)

        self.assertEqual(record.outcome, TURN_MISSED)
        self.assertEqual(record.liters_dispensed, 0)
        self.assertEqual(manager.queue_size(), 98)
        self.assertEqual(manager.missed_stack_size(), 2)
        stack_snapshot = manager.get_missed_stack_snapshot()
        self.assertEqual(stack_snapshot.get(0).family_id, "FAM-002")
        self.assertEqual(stack_snapshot.get(1).family_id, "FAM-001")
        self.assertEqual(stack_snapshot.get(1).status, FAMILY_MISSED)
        self.assertEqual(manager.peek_next_family().family_id, "FAM-003")

    def test_shortage_pauses_queue_without_losing_order(self) -> None:
        manager = _build_manager()
        manager.serve_next_turn(True)
        manager.serve_next_turn(False)
        front_before = manager._queue._front
        rear_before = manager._queue._rear

        manager.handle_water_shortage()
        for _ in range(3):
            record = manager.serve_next_turn(True)
            self.assertEqual(record.outcome, TURN_PAUSED_SHORTAGE)
            self.assertEqual(record.liters_dispensed, 0)
            self.assertEqual(record.borehole_state, BOREHOLE_DRY)
            self.assertEqual(record.family_id, "FAM-003")
        manager.serve_next_turn(False)

        self.assertIs(manager._queue._front, front_before)
        self.assertIs(manager._queue._rear, rear_before)
        self.assertEqual(manager.missed_stack_size(), 1)
        self.assertEqual(manager.queue_size(), 99)

        manager.resume_after_shortage()
        resumed = manager.serve_next_turn(True)
        self.assertEqual(resumed.outcome, TURN_SERVED)
        self.assertEqual(resumed.family_id, "FAM-003")

    def test_recover_last_missed_family_rejoins_at_rear(self) -> None:
        manager = _build_manager(5)
        manager.serve_next_turn(False)
        manager.serve_next_turn(False)

        record = manager.recover_last_missed_family(day=2, turn_number=1)

        self.assertEqual(record.outcome, TURN_RECOVERED)
        self.assertEqual(record.family_id, "FAM-002")
        self.assertEqual(manager._queue._rear.data.family_id, "FAM-002")
        self.assertEqual(manager.queue_size(), 4)
        self.assertEqual(manager.missed_stack_size(), 1)

        manager.recover_last_missed_family()
        with self.assertRaises(IndexError):
            manager.recover_last_missed_family()

    def test_empty_queue_turn(self) -> None:
        manager = RotationManager(FamilyRegistry(capacity=3), Borehole())
        manager.load_families_into_queue()

        record = manager.serve_next_turn(True)

        self.assertIsNone(manager.peek_next_family())
        self.assertIsNone(manager.peek_rear_family())
        self.assertEqual(record.outcome, TURN_EMPTY_QUEUE)
        self.assertIsNone(record.family_id)

    def test_invalid_constructor_arguments(self) -> None:
        registry = FamilyRegistry()
        with self.assertRaises(TypeError):
            RotationManager("registry", Borehole())
        with self.assertRaises(TypeError):
            RotationManager(registry, "borehole")
        with self.assertRaises(ValueError):
            RotationManager(registry, Borehole(), slot_liters=0)
