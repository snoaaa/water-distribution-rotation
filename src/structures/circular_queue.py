"""Pointer-based Circular Queue implemented on top of a Linked List.

Critical Grading Constraint (Project 3):
- Implement CircularQueue using linked Node pointers (`rear.next -> front`).
- Do NOT use the modulo (`%`) array-index trick or built-in deque/queue classes.
"""

from __future__ import annotations

from src.structures.array import FixedArray
from src.structures.node import Node


class CircularQueue:
    """FIFO circular queue backed by circularly linked Node references.

    Invariant (when non-empty):
        - `_front` points to the next family to be served.
        - `_rear` points to the most recently queued/rotated family.
        - `_rear.next` always points back to `_front`.
    """

    def __init__(self) -> None:
        """Initialize an empty circular queue with front/rear pointers."""
        self._front: Node | None = None
        self._rear: Node | None = None
        self._size: int = 0

    def is_empty(self) -> bool:
        """Return True if there are no families in the circular queue."""
        return self._front is None

    def size(self) -> int:
        """Return the current number of nodes in the circular queue."""
        return self._size

    def enqueue(self, data: object) -> None:
        """Insert a new node at the rear while keeping `rear.next -> front`."""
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
        """Remove and return the front node's payload while maintaining circularity."""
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
        """Return the payload at `_front` without modifying pointers."""
        if self._front is None:
            raise IndexError("Cannot peek into an empty CircularQueue.")
        return self._front.data

    def rotate_front_to_rear(self) -> object:
        """Advance front/rear pointers one step so the served family moves to the back.

        Note:
            Must move pointers directly (`_rear = _front; _front = _front.next`)
            without using modulo arithmetic or reallocating nodes unnecessarily.
        """
        if self._front is None or self._rear is None:
            raise IndexError("Cannot rotate an empty CircularQueue.")
        served = self._front
        self._rear = self._front
        self._front = self._front.next
        return served.data

    def traverse_full_cycle(self) -> FixedArray:
        """Walk one complete cycle starting from `_front` back to `_front` via pointers.

        Returns:
            FixedArray snapshot showing the full circular traversal in order.
        """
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
        """Return a readable summary of the circular queue from front to rear."""
        if self._front is None or self._rear is None:
            return "CircularQueue(size=0, front=None, rear=None)"
        return (
            f"CircularQueue(size={self._size}, "
            f"front={self._front.data!r}, rear={self._rear.data!r})"
        )
