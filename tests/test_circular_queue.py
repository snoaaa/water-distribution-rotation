"""Unit tests for the pointer-based CircularQueue (NO modulo trick)."""

from __future__ import annotations

import unittest

from src.structures.circular_queue import CircularQueue


class TestCircularQueue(unittest.TestCase):
    """Test cases for circular linked-list queue operations and full-cycle tracing."""

    def _assert_circular_invariant(self, queue: CircularQueue) -> None:
        front = queue._front
        rear = queue._rear
        if front is None or rear is None:
            self.fail("Expected non-empty CircularQueue with _front and _rear set.")
        self.assertIs(rear.next, front)

    def test_empty_queue_state_and_errors(self) -> None:
        """Verify empty queue state and IndexError on peek, dequeue, and rotate."""
        queue = CircularQueue()
        self.assertTrue(queue.is_empty())
        self.assertEqual(queue.size(), 0)
        self.assertIsNone(queue._front)
        self.assertIsNone(queue._rear)
        self.assertEqual(repr(queue), "CircularQueue(size=0, front=None, rear=None)")

        empty_snapshot = queue.traverse_full_cycle()
        self.assertEqual(empty_snapshot.size(), 0)

        with self.assertRaises(IndexError):
            queue.peek_front()
        with self.assertRaises(IndexError):
            queue.dequeue()
        with self.assertRaises(IndexError):
            queue.rotate_front_to_rear()

    def test_enqueue_maintains_rear_to_front_pointer(self) -> None:
        """Verify rear.next always points back to front."""
        queue = CircularQueue()
        queue.enqueue("FAM-001")
        self.assertEqual(queue.size(), 1)
        self.assertIs(queue._front, queue._rear)
        self._assert_circular_invariant(queue)
        self.assertEqual(queue.peek_front(), "FAM-001")

        queue.enqueue("FAM-002")
        queue.enqueue("FAM-003")
        self.assertEqual(queue.size(), 3)
        self.assertEqual(queue.peek_front(), "FAM-001")
        self._assert_circular_invariant(queue)
        self.assertEqual(
            repr(queue),
            "CircularQueue(size=3, front='FAM-001', rear='FAM-003')",
        )

    def test_rotate_front_to_rear_advances_pointers(self) -> None:
        """Verify served family moves to the back without modulo arithmetic."""
        single = CircularQueue()
        single.enqueue("ONLY")
        only_node = single._front
        self.assertEqual(single.rotate_front_to_rear(), "ONLY")
        self.assertIs(single._front, only_node)
        self.assertIs(single._rear, only_node)
        self._assert_circular_invariant(single)

        queue = CircularQueue()
        queue.enqueue("FAM-001")
        queue.enqueue("FAM-002")
        queue.enqueue("FAM-003")
        first_node = queue._front

        self.assertEqual(queue.rotate_front_to_rear(), "FAM-001")
        self.assertEqual(queue.peek_front(), "FAM-002")
        self.assertIs(queue._rear, first_node)
        self._assert_circular_invariant(queue)

        self.assertEqual(queue.rotate_front_to_rear(), "FAM-002")
        self.assertEqual(queue.peek_front(), "FAM-003")
        self._assert_circular_invariant(queue)

        self.assertEqual(queue.rotate_front_to_rear(), "FAM-003")
        self.assertIs(queue._front, first_node)
        self.assertEqual(queue.peek_front(), "FAM-001")
        self._assert_circular_invariant(queue)

    def test_dequeue_single_node_resets_pointers(self) -> None:
        """Verify dequeuing from multi-node down to last node updates pointers cleanly."""
        queue = CircularQueue()
        queue.enqueue("FAM-001")
        queue.enqueue("FAM-002")
        queue.enqueue("FAM-003")

        self.assertEqual(queue.dequeue(), "FAM-001")
        self.assertEqual(queue.size(), 2)
        self.assertEqual(queue.peek_front(), "FAM-002")
        self._assert_circular_invariant(queue)

        self.assertEqual(queue.dequeue(), "FAM-002")
        self.assertEqual(queue.size(), 1)
        self.assertIs(queue._front, queue._rear)
        self._assert_circular_invariant(queue)

        self.assertEqual(queue.dequeue(), "FAM-003")
        self.assertTrue(queue.is_empty())
        self.assertEqual(queue.size(), 0)
        self.assertIsNone(queue._front)
        self.assertIsNone(queue._rear)

        queue.enqueue("FAM-004")
        self.assertEqual(queue.size(), 1)
        self.assertEqual(queue.peek_front(), "FAM-004")
        self._assert_circular_invariant(queue)

    def test_traverse_full_cycle_returns_all_nodes_once(self) -> None:
        """Verify full-cycle traversal visits each family once and terminates."""
        queue = CircularQueue()
        for index in range(1, 101):
            queue.enqueue(f"FAM-{index:03d}")

        initial_snapshot = queue.traverse_full_cycle()
        self.assertEqual(initial_snapshot.size(), 100)
        self.assertEqual(initial_snapshot.get(0), "FAM-001")
        self.assertEqual(initial_snapshot.get(99), "FAM-100")

        queue.rotate_front_to_rear()
        queue.rotate_front_to_rear()
        rotated_snapshot = queue.traverse_full_cycle()
        self.assertEqual(rotated_snapshot.size(), 100)
        self.assertEqual(rotated_snapshot.get(0), "FAM-003")
        self.assertEqual(rotated_snapshot.get(98), "FAM-001")
        self.assertEqual(rotated_snapshot.get(99), "FAM-002")
