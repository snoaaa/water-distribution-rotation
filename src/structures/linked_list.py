"""Singly LinkedList implemented from scratch using Node pointers."""

from __future__ import annotations

from src.structures.node import Node


class LinkedList:
    """Pointer-based singly linked list.

    Constraints:
        - Do NOT use built-in list growth methods or external collections.
    """

    def __init__(self) -> None:
        """Initialize an empty linked list with head, tail, and count."""
        raise NotImplementedError("TODO: Initialize _head = None, _tail = None, _size = 0.")

    def is_empty(self) -> bool:
        """Return True if the list contains no nodes."""
        raise NotImplementedError("TODO: Return whether _head is None.")

    def size(self) -> int:
        """Return the number of nodes in the list."""
        raise NotImplementedError("TODO: Return _size.")

    def insert_front(self, data: object) -> None:
        """Create a new Node and link it at the head of the list."""
        raise NotImplementedError("TODO: Link new Node as _head (updating _tail if empty).")

    def insert_rear(self, data: object) -> None:
        """Create a new Node and link it at the tail of the list."""
        raise NotImplementedError("TODO: Link new Node after _tail (updating _head if empty).")

    def remove_front(self) -> object:
        """Remove and return the head node's payload, raising an error if empty."""
        raise NotImplementedError("TODO: Unlink _head node and advance _head pointer.")

    def peek_front(self) -> object:
        """Return the head node's payload without removing it."""
        raise NotImplementedError("TODO: Return _head.data or raise IndexError if empty.")

    def find(self, target: object) -> Node | None:
        """Traverse nodes from _head to locate a matching payload."""
        raise NotImplementedError("TODO: Walk current = current.next until target matches or None.")

    def remove_value(self, target: object) -> bool:
        """Unlink the first node matching `target` and return True if removed."""
        raise NotImplementedError("TODO: Track previous/current pointers and bypass matched node.")

    def __repr__(self) -> str:
        """Return a readable summary of the linked list nodes."""
        raise NotImplementedError("TODO: Traverse from _head to format LinkedList state.")
