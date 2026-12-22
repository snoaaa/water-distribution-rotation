"""Unit tests for the FamilyRegistry backed by FixedArray(100)."""

from __future__ import annotations

import unittest

from src.models.family import Family
from src.services.family_registry import FamilyRegistry


class TestFamilyRegistry(unittest.TestCase):
    def test_default_initialization_registers_100_families_in_order(self) -> None:
        registry = FamilyRegistry()
        registry.initialize_default_families()

        self.assertEqual(registry.total_registered(), 100)
        self.assertTrue(registry.get_all_families().is_full())
        self.assertEqual(registry.get_family_by_index(0).family_id, "FAM-001")
        self.assertEqual(registry.get_family_by_index(99).family_id, "FAM-100")

    def test_find_family_by_id(self) -> None:
        registry = FamilyRegistry()
        registry.initialize_default_families()

        found = registry.find_family_by_id("FAM-042")
        self.assertIsNotNone(found)
        self.assertIs(found, registry.get_family_by_index(41))
        self.assertIsNone(registry.find_family_by_id("FAM-999"))

        numeric_registry = FamilyRegistry(capacity=2)
        numeric_registry.register_family(Family(1, "Bello Ali"))
        self.assertIsNotNone(numeric_registry.find_family_by_id(1))
        self.assertIsNone(numeric_registry.find_family_by_id(True))

    def test_duplicate_id_is_rejected(self) -> None:
        registry = FamilyRegistry(capacity=5)
        registry.register_family(Family("FAM-001", "Amina Moussa"))

        with self.assertRaises(ValueError):
            registry.register_family(Family("FAM-001", "Another Head"))
        self.assertEqual(registry.total_registered(), 1)

    def test_101st_family_overflows(self) -> None:
        registry = FamilyRegistry()
        registry.initialize_default_families()

        with self.assertRaises(OverflowError):
            registry.register_family(Family("FAM-101", "Late Arrival"))
        with self.assertRaises(OverflowError):
            registry.initialize_default_families(1)

    def test_invalid_inputs(self) -> None:
        registry = FamilyRegistry(capacity=3)
        with self.assertRaises(TypeError):
            registry.register_family("FAM-001")
        with self.assertRaises(ValueError):
            registry.initialize_default_families(0)
        with self.assertRaises(TypeError):
            registry.initialize_default_families("3")
        with self.assertRaises(IndexError):
            registry.get_family_by_index(0)
