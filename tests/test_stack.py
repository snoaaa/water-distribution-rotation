"""Unit tests for the pointer-based LIFO Stack (missed turns)."""

from __future__ import annotations

import unittest

from src.structures.stack import Stack  # noqa: F401


@unittest.skip("Skeleton test — implement alongside src/structures/stack.py")
class TestStack(unittest.TestCase):
    """Test cases for LIFO push, pop, peek, and empty-stack handling."""

    def test_push_and_pop_lifo_order(self) -> None:
        """Verify last pushed missed family is popped first."""

    def test_peek_does_not_remove_top(self) -> None:
        """Verify peek returns top element without changing stack size."""

    def test_pop_empty_stack_raises_error(self) -> None:
        """Verify popping an empty stack raises an explicit error."""
