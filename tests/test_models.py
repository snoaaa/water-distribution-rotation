"""Unit tests for Family, Borehole, TurnRecord, and SimulationSummary models."""

from __future__ import annotations

import unittest

from src.config import (
    BOREHOLE_ACTIVE,
    BOREHOLE_DRY,
    FAMILY_MISSED,
    FAMILY_SERVED,
    FAMILY_WAITING,
    TURN_PAUSED_SHORTAGE,
    TURN_SERVED,
)
from src.models.borehole import Borehole
from src.models.family import Family
from src.models.records import SimulationSummary, TurnRecord


class TestModels(unittest.TestCase):
    def test_family_initialization_and_validation(self) -> None:
        family = Family("FAM-001", "Amina Moussa", "North Quarter")
        self.assertEqual(family.family_id, "FAM-001")
        self.assertEqual(family.head_name, "Amina Moussa")
        self.assertEqual(family.quarter, "North Quarter")
        self.assertEqual(family.total_liters_received, 0)
        self.assertEqual(family.turns_served, 0)
        self.assertEqual(family.turns_missed, 0)
        self.assertEqual(family.status, FAMILY_WAITING)
        self.assertIn("FAM-001", repr(family))
        self.assertIn("North Quarter", repr(family))

        numeric_family = Family(1, "Bello Ali")
        self.assertEqual(numeric_family.family_id, 1)
        self.assertEqual(numeric_family.quarter, "")

        for bad_id in ("", "   ", 0, -3):
            with self.assertRaises(ValueError):
                Family(bad_id, "Amina Moussa")
        with self.assertRaises(TypeError):
            Family(True, "Amina Moussa")
        for bad_name in ("", "   "):
            with self.assertRaises(ValueError):
                Family("FAM-001", bad_name)

    def test_family_record_served_updates_liters_and_count(self) -> None:
        family = Family("FAM-001", "Amina Moussa")
        family.record_served(20)
        family.record_served(20)

        self.assertEqual(family.total_liters_received, 40)
        self.assertEqual(family.turns_served, 2)
        self.assertEqual(family.turns_missed, 0)
        self.assertEqual(family.status, FAMILY_SERVED)

        for bad_liters in (0, -20):
            with self.assertRaises(ValueError):
                family.record_served(bad_liters)
        with self.assertRaises(TypeError):
            family.record_served(True)

    def test_family_record_missed_updates_missed_counter(self) -> None:
        family = Family("FAM-002", "Ibrahim Oumarou")
        family.record_missed()
        self.assertEqual(family.turns_missed, 1)
        self.assertEqual(family.turns_served, 0)
        self.assertEqual(family.total_liters_received, 0)
        self.assertEqual(family.status, FAMILY_MISSED)

        family.record_served(20)
        self.assertEqual(family.turns_served, 1)
        self.assertEqual(family.turns_missed, 1)
        self.assertEqual(family.status, FAMILY_SERVED)

    def test_borehole_shortage_pauses_and_prevents_dispensing(self) -> None:
        borehole = Borehole()
        self.assertTrue(borehole.is_active())
        self.assertFalse(borehole.is_paused())
        self.assertEqual(borehole.state, BOREHOLE_ACTIVE)
        self.assertEqual(borehole.dispense_slot(20), 20)

        borehole.trigger_shortage()
        self.assertFalse(borehole.is_active())
        self.assertTrue(borehole.is_paused())
        self.assertEqual(borehole.state, BOREHOLE_DRY)
        self.assertEqual(borehole.dispense_slot(20), 0)
        self.assertIn("DRY", repr(borehole))

        borehole.restore_water()
        self.assertTrue(borehole.is_active())
        self.assertFalse(borehole.is_paused())
        self.assertEqual(borehole.state, BOREHOLE_ACTIVE)
        self.assertEqual(borehole.dispense_slot(20), 20)

        with self.assertRaises(ValueError):
            Borehole("   ")
        with self.assertRaises(ValueError):
            borehole.dispense_slot(0)
        with self.assertRaises(TypeError):
            borehole.dispense_slot(True)

    def test_turn_record_and_simulation_summary(self) -> None:
        turn = TurnRecord(
            day=1,
            turn_number=2,
            family_id="FAM-001",
            outcome=TURN_SERVED,
            liters_dispensed=20,
            borehole_state=BOREHOLE_ACTIVE,
            note="Served 20L slot",
        )
        self.assertEqual(turn.day, 1)
        self.assertEqual(turn.turn_number, 2)
        self.assertEqual(turn.family_id, "FAM-001")
        self.assertEqual(turn.outcome, TURN_SERVED)
        self.assertEqual(turn.liters_dispensed, 20)
        self.assertEqual(turn.borehole_state, BOREHOLE_ACTIVE)
        self.assertEqual(turn.note, "Served 20L slot")
        self.assertIn("FAM-001", repr(turn))

        paused_turn = TurnRecord(
            day=2,
            turn_number=1,
            family_id=None,
            outcome=TURN_PAUSED_SHORTAGE,
            liters_dispensed=0,
            borehole_state=BOREHOLE_DRY,
        )
        self.assertIsNone(paused_turn.family_id)
        self.assertNotIn("note=", repr(paused_turn))

        with self.assertRaises(ValueError):
            TurnRecord(-1, 1, "FAM-001", TURN_SERVED, 20, BOREHOLE_ACTIVE)
        with self.assertRaises(ValueError):
            TurnRecord(1, 1, "FAM-001", " ", 20, BOREHOLE_ACTIVE)

        summary = SimulationSummary(
            days_simulated=7,
            turns_executed=21,
            total_liters_dispensed=360,
            turns_served=18,
            turns_missed=2,
            shortage_pauses=1,
            remaining_missed_stack_size=2,
        )
        self.assertEqual(summary.days_simulated, 7)
        self.assertEqual(summary.turns_executed, 21)
        self.assertEqual(summary.total_liters_dispensed, 360)
        self.assertEqual(summary.turns_served, 18)
        self.assertEqual(summary.turns_missed, 2)
        self.assertEqual(summary.shortage_pauses, 1)
        self.assertEqual(summary.remaining_missed_stack_size, 2)
        self.assertIn("days=7", repr(summary))
        self.assertIn("liters=360", repr(summary))

        with self.assertRaises(ValueError):
            SimulationSummary(7, 21, -1, 18, 2, 1, 2)
        with self.assertRaises(TypeError):
            SimulationSummary(True, 21, 360, 18, 2, 1, 2)
