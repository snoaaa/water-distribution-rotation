"""Unit tests for the custom FixedArray structure."""

from __future__ import annotations

import unittest

from src.structures.array import FixedArray


class TestFixedArray(unittest.TestCase):
    """Test cases for FixedArray capacity, indexing, and bounds checks."""

    def test_invalid_capacity_raises_error(self) -> None:
        """Verify zero, negative, or non-integer capacity raises an explicit error."""
        for bad_capacity in (0, -1, -100):
            with self.assertRaises(ValueError):
                FixedArray(bad_capacity)
        for bad_type in (True, "100", 10.5):
            with self.assertRaises(TypeError):
                FixedArray(bad_type)

    def test_initial_empty_state(self) -> None:
        """Verify newly created FixedArray(100) has size 0 and capacity 100."""
        families = FixedArray(100)
        self.assertEqual(families.capacity(), 100)
        self.assertEqual(families.size(), 0)
        self.assertTrue(families.is_empty())
        self.assertFalse(families.is_full())
        self.assertEqual(len(families._slots), 100)
        self.assertEqual(repr(families), "FixedArray(size=0, capacity=100)")

    def test_add_and_get_within_capacity(self) -> None:
        """Verify items added manually can be retrieved by index."""
        families = FixedArray(100)
        for index in range(100):
            families.add(f"FAM-{index + 1:03d}")

        self.assertEqual(families.size(), 100)
        self.assertFalse(families.is_empty())
        self.assertTrue(families.is_full())
        self.assertEqual(len(families._slots), 100)
        self.assertEqual(families.get(0), "FAM-001")
        self.assertEqual(families.get(49), "FAM-050")
        self.assertEqual(families.get(99), "FAM-100")

    def test_capacity_overflow_raises_error(self) -> None:
        """Verify adding beyond fixed capacity raises OverflowError."""
        families = FixedArray(2)
        families.add("FAM-001")
        families.add("FAM-002")

        with self.assertRaises(OverflowError):
            families.add("FAM-003")

        self.assertEqual(families.size(), 2)
        self.assertEqual(len(families._slots), 2)

    def test_set_updates_existing_slot(self) -> None:
        """Verify set replaces an existing active slot without changing size."""
        families = FixedArray(5)
        families.add("FAM-001")
        families.add("FAM-002")
        families.set(1, "FAM-002-UPDATED")

        self.assertEqual(families.size(), 2)
        self.assertEqual(families.get(0), "FAM-001")
        self.assertEqual(families.get(1), "FAM-002-UPDATED")

    def test_out_of_bounds_index_raises_error(self) -> None:
        """Verify negative, unallocated, or out-of-range get/set raises IndexError."""
        families = FixedArray(5)
        with self.assertRaises(IndexError):
            families.get(0)
        with self.assertRaises(IndexError):
            families.set(0, "FAM-001")

        families.add("FAM-001")
        families.add("FAM-002")

        for bad_index in (-1, 2, 4, 5):
            with self.assertRaises(IndexError):
                families.get(bad_index)
            with self.assertRaises(IndexError):
                families.set(bad_index, "X")

        for bad_type in (True, "0"):
            with self.assertRaises(TypeError):
                families.get(bad_type)
            with self.assertRaises(TypeError):
                families.set(bad_type, "X")

    def test_index_of_scans_only_active_slots(self) -> None:
        """Verify index_of returns first match in active range or -1 if absent."""
        families = FixedArray(5)
        self.assertEqual(families.index_of(None), -1)

        families.add("FAM-001")
        families.add("FAM-002")
        families.add("FAM-001")
        self.assertEqual(families.index_of(None), -1)
        self.assertEqual(families.index_of("FAM-001"), 0)
        self.assertEqual(families.index_of("FAM-002"), 1)
        self.assertEqual(families.index_of("FAM-999"), -1)

        families.add(None)
        self.assertEqual(families.index_of(None), 3)
