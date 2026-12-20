"""Unit tests for Node and custom pointer-based LinkedList."""

from __future__ import annotations

import unittest

from src.structures.linked_list import LinkedList
from src.structures.node import Node


def _collect_via_pointers(linked_list: LinkedList) -> tuple[object, ...]:
    """Walk `_head` pointers manually to collect payloads in order."""

    def _iter_payloads():
        current = linked_list._head
        while current is not None:
            yield current.data
            current = current.next

    return tuple(_iter_payloads())


class TestNode(unittest.TestCase):
    """Test cases for singly-linked Node pointer behavior and formatting."""

    def test_stores_data_and_default_next_pointer(self) -> None:
        """Verify Node stores payload and defaults next pointer to None."""
        node = Node("FAM-001")
        self.assertEqual(node.data, "FAM-001")
        self.assertIsNone(node.next)
        self.assertEqual(repr(node), "Node(data='FAM-001', next=None)")

    def test_links_next_node_and_avoids_cycle_recursion_in_repr(self) -> None:
        """Verify Node links to next_node and formats cycles without RecursionError."""
        tail = Node("FAM-002")
        head = Node("FAM-001", tail)
        self.assertIs(head.next, tail)
        self.assertEqual(repr(head), "Node(data='FAM-001', next=Node(...))")

        tail.next = head
        self.assertEqual(repr(tail), "Node(data='FAM-002', next=Node(...))")

    def test_rejects_non_node_next_pointer(self) -> None:
        """Verify passing a non-Node object as next_node raises TypeError."""
        with self.assertRaises(TypeError):
            Node("FAM-001", "not-a-node")


class TestLinkedList(unittest.TestCase):
    """Test cases for singly linked list insertion, traversal, and removal."""

    def _assert_tail(self, linked_list: LinkedList, expected_data: object) -> None:
        tail = linked_list._tail
        if tail is None:
            self.fail("Expected non-None _tail node.")
        self.assertEqual(tail.data, expected_data)
        self.assertIsNone(tail.next)

    def test_empty_state_and_boundary_errors(self) -> None:
        """Verify empty list state and IndexError on remove_front/peek_front."""
        linked = LinkedList()
        self.assertTrue(linked.is_empty())
        self.assertEqual(linked.size(), 0)
        self.assertIsNone(linked._head)
        self.assertIsNone(linked._tail)
        self.assertIsNone(linked.find("FAM-001"))
        self.assertFalse(linked.remove_value("FAM-001"))
        self.assertEqual(repr(linked), "LinkedList(empty)")

        with self.assertRaises(IndexError):
            linked.peek_front()
        with self.assertRaises(IndexError):
            linked.remove_front()

    def test_insert_front_and_rear_order(self) -> None:
        """Verify head/tail pointers stay consistent after front/rear insertions."""
        linked = LinkedList()
        linked.insert_front("FAM-002")
        self.assertIs(linked._head, linked._tail)
        self.assertEqual(linked.peek_front(), "FAM-002")

        linked.insert_rear("FAM-003")
        linked.insert_front("FAM-001")
        linked.insert_rear("FAM-004")

        self.assertFalse(linked.is_empty())
        self.assertEqual(linked.size(), 4)
        self.assertEqual(linked.peek_front(), "FAM-001")
        self._assert_tail(linked, "FAM-004")
        self.assertEqual(
            _collect_via_pointers(linked),
            ("FAM-001", "FAM-002", "FAM-003", "FAM-004"),
        )
        self.assertEqual(
            repr(linked),
            "LinkedList('FAM-001' -> 'FAM-002' -> 'FAM-003' -> 'FAM-004')",
        )

    def test_insert_rear_on_empty_initializes_head_and_tail(self) -> None:
        """Verify insert_rear on an empty list sets both _head and _tail."""
        linked = LinkedList()
        linked.insert_rear("FAM-001")
        self.assertEqual(linked.size(), 1)
        self.assertIs(linked._head, linked._tail)
        self.assertEqual(linked.peek_front(), "FAM-001")

    def test_remove_front_from_single_and_multi_node(self) -> None:
        """Verify unlinking head updates _head and _tail accurately."""
        linked = LinkedList()
        linked.insert_rear("FAM-001")
        linked.insert_rear("FAM-002")
        linked.insert_rear("FAM-003")

        self.assertEqual(linked.remove_front(), "FAM-001")
        self.assertEqual(linked.size(), 2)
        self.assertEqual(linked.peek_front(), "FAM-002")
        self._assert_tail(linked, "FAM-003")

        self.assertEqual(linked.remove_front(), "FAM-002")
        self.assertEqual(linked.size(), 1)
        self.assertIs(linked._head, linked._tail)

        self.assertEqual(linked.remove_front(), "FAM-003")
        self.assertTrue(linked.is_empty())
        self.assertEqual(linked.size(), 0)
        self.assertIsNone(linked._head)
        self.assertIsNone(linked._tail)

        linked.insert_rear("FAM-004")
        self.assertEqual(linked.size(), 1)
        self.assertEqual(linked.peek_front(), "FAM-004")

    def test_find_returns_matching_node_or_none(self) -> None:
        """Verify pointer walk finds head, middle, tail, first duplicate, or None."""
        linked = LinkedList()
        linked.insert_rear("FAM-001")
        linked.insert_rear("FAM-002")
        linked.insert_rear("FAM-001")
        linked.insert_rear(None)

        self.assertIs(linked.find("FAM-001"), linked._head)
        found_mid = linked.find("FAM-002")
        if found_mid is None:
            self.fail("Expected to find node for 'FAM-002'.")
        self.assertEqual(found_mid.data, "FAM-002")
        self.assertIs(linked.find(None), linked._tail)
        self.assertIsNone(linked.find("FAM-999"))

    def test_remove_value_head_middle_tail_single_and_missing(self) -> None:
        """Verify removing single, head, middle, tail, duplicate, or missing values."""
        single = LinkedList()
        single.insert_rear("ONLY")
        self.assertTrue(single.remove_value("ONLY"))
        self.assertTrue(single.is_empty())
        self.assertEqual(single.size(), 0)
        self.assertIsNone(single._head)
        self.assertIsNone(single._tail)

        linked = LinkedList()
        linked.insert_rear("A")
        linked.insert_rear("B")
        linked.insert_rear("C")
        linked.insert_rear("B")
        linked.insert_rear("D")

        self.assertFalse(linked.remove_value("MISSING"))
        self.assertEqual(linked.size(), 5)

        self.assertTrue(linked.remove_value("B"))
        self.assertEqual(_collect_via_pointers(linked), ("A", "C", "B", "D"))
        self.assertEqual(linked.size(), 4)

        self.assertTrue(linked.remove_value("A"))
        self.assertEqual(_collect_via_pointers(linked), ("C", "B", "D"))
        self.assertEqual(linked.peek_front(), "C")

        self.assertTrue(linked.remove_value("D"))
        self.assertEqual(_collect_via_pointers(linked), ("C", "B"))
        self._assert_tail(linked, "B")
        self.assertEqual(linked.size(), 2)
