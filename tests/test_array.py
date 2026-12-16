"""Unit tests for the custom FixedArray structure."""

from __future__ import annotations

import unittest

from src.structures.array import FixedArray  # noqa: F401


@unittest.skip("Skeleton test — implement alongside src/structures/array.py")
class TestFixedArray(unittest.TestCase):
    """Test cases for FixedArray capacity, indexing, and bounds checks."""

    def test_initial_empty_state(self) -> None:
        """Verify newly created FixedArray(100) has size 0 and capacity 100."""

    def test_add_and_get_within_capacity(self) -> None:
        """Verify items added manually can be retrieved by index."""

    def test_capacity_overflow_raises_error(self) -> None:
        """Verify adding beyond fixed capacity raises IndexError or OverflowError."""

    def test_out_of_bounds_index_raises_error(self) -> None:
        """Verify negative or out-of-range get/set raises IndexError."""
