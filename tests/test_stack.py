"""Unit tests for the pointer-based LIFO Stack (missed turns)."""

from __future__ import annotations

import unittest

from src.structures.stack import Stack


class TestStack(unittest.TestCase):
    """Test cases for LIFO push, pop, peek, and empty-stack handling."""

    def test_empty_state_and_errors(self) -> None:
        """Verify empty stack state and IndexError on pop and peek."""
        stack = Stack()
        self.assertTrue(stack.is_empty())
        self.assertEqual(stack.size(), 0)
        self.assertIsNone(stack._top)
        self.assertEqual(repr(stack), "Stack(size=0, top=None)")
        self.assertEqual(stack.traverse_top_to_bottom().size(), 0)

        with self.assertRaises(IndexError):
            stack.peek()
        with self.assertRaises(IndexError):
            stack.pop()

    def test_push_and_pop_lifo_order(self) -> None:
        """Verify last pushed missed family is popped first."""
        stack = Stack()
        stack.push("FAM-001")
        stack.push("FAM-002")
        stack.push("FAM-003")

        self.assertFalse(stack.is_empty())
        self.assertEqual(stack.size(), 3)
        self.assertEqual(repr(stack), "Stack(size=3, top='FAM-003')")

        self.assertEqual(stack.pop(), "FAM-003")
        self.assertEqual(stack.pop(), "FAM-002")
        self.assertEqual(stack.pop(), "FAM-001")
        self.assertTrue(stack.is_empty())
        self.assertEqual(stack.size(), 0)
        self.assertIsNone(stack._top)

        stack.push("FAM-004")
        self.assertEqual(stack.size(), 1)
        self.assertEqual(stack.pop(), "FAM-004")

    def test_peek_does_not_remove_top(self) -> None:
        """Verify peek returns top element without changing stack size."""
        stack = Stack()
        stack.push("FAM-001")
        stack.push("FAM-002")
        top_node = stack._top

        self.assertEqual(stack.peek(), "FAM-002")
        self.assertEqual(stack.peek(), "FAM-002")
        self.assertEqual(stack.size(), 2)
        self.assertIs(stack._top, top_node)
        self.assertEqual(stack.pop(), "FAM-002")

    def test_pop_empty_stack_raises_error(self) -> None:
        """Verify popping an empty stack raises an explicit error."""
        stack = Stack()
        with self.assertRaises(IndexError):
            stack.pop()

        stack.push("FAM-001")
        stack.pop()
        with self.assertRaises(IndexError):
            stack.pop()

    def test_traverse_top_to_bottom_preserves_stack(self) -> None:
        """Verify snapshot returns items top-to-bottom without altering stack state."""
        stack = Stack()
        for index in range(1, 101):
            stack.push(f"FAM-{index:03d}")

        top_before = stack._top
        snapshot = stack.traverse_top_to_bottom()
        self.assertEqual(snapshot.size(), 100)
        self.assertEqual(snapshot.get(0), "FAM-100")
        self.assertEqual(snapshot.get(99), "FAM-001")
        self.assertEqual(stack.size(), 100)
        self.assertIs(stack._top, top_before)
        self.assertEqual(stack.pop(), "FAM-100")
        self.assertEqual(stack.size(), 99)
