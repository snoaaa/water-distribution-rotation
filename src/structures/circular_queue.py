"""Pointer-based CircularQueue using linked Nodes (_rear.next -> _front, no modulo)."""

from __future__ import annotations

from src.structures.array import FixedArray
from src.structures.node import Node


class CircularQueue:
    """FIFO circular queue keeping `_rear.next is _front` whenever non-empty."""

    def __init__(self) -> None:
        self._front: Node | None = None
        self._rear: Node | None = None
        self._size: int = 0

    def is_empty(self) -> bool:
        return self._front is None

    def size(self) -> int:
        return self._size

    def enqueue(self, data: object) -> None:
        new_node = Node(data)
        if self._front is None or self._rear is None:
            new_node.next = new_node
            self._front = new_node
            self._rear = new_node
        else:
            new_node.next = self._front
            self._rear.next = new_node
            self._rear = new_node
        self._size += 1

    def dequeue(self) -> object:
        if self._front is None or self._rear is None:
            raise IndexError("Cannot dequeue from an empty CircularQueue.")
        removed = self._front
        if self._front is self._rear:
            self._front = None
            self._rear = None
        else:
            self._front = removed.next
            self._rear.next = self._front
        removed.next = None
        self._size -= 1
        return removed.data

    def peek_front(self) -> object:
        if self._front is None:
            raise IndexError("Cannot peek into an empty CircularQueue.")
        return self._front.data

    def peek_rear(self) -> object:
        if self._rear is None:
            raise IndexError("Cannot peek into an empty CircularQueue.")
        return self._rear.data

    def rotate_front_to_rear(self) -> object:
        """Move `_front` to `_rear` via pointer advancement without modulo."""
        if self._front is None or self._rear is None:
            raise IndexError("Cannot rotate an empty CircularQueue.")
        served = self._front
        self._rear = self._front
        self._front = self._front.next
        return served.data

    def traverse_full_cycle(self) -> FixedArray:
        """Walk one full cycle from `_front` back to `_front` into a FixedArray."""
        if self._front is None:
            return FixedArray(1)
        snapshot = FixedArray(self._size)
        current: Node | None = self._front
        while current is not None:
            snapshot.add(current.data)
            current = current.next
            if current is self._front:
                break
        return snapshot

    def __repr__(self) -> str:
        if self._front is None or self._rear is None:
            return "CircularQueue(size=0, front=None, rear=None)"
        return (
            f"CircularQueue(size={self._size}, "
            f"front={self._front.data!r}, rear={self._rear.data!r})"
        )
