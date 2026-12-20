"""Pointer-based LIFO Stack implemented from scratch for missed turns."""

from __future__ import annotations

from src.structures.array import FixedArray
from src.structures.node import Node


class Stack:
    """Last-In, First-Out (LIFO) stack backed by linked Node pointers.

    Used in Project 3 to record families that missed their water distribution turn.
    Constraints:
        - Do NOT use Python list.append() / list.pop() or stack libraries.
    """

    def __init__(self) -> None:
        """Initialize an empty stack with `_top = None` and `_size = 0`."""
        self._top: Node | None = None
        self._size: int = 0

    def is_empty(self) -> bool:
        """Return True when the stack contains no missed-turn records."""
        return self._top is None

    def size(self) -> int:
        """Return the number of entries currently on the stack."""
        return self._size

    def push(self, data: object) -> None:
        """Push a missed-turn entry onto the top of the stack via Node linking."""
        self._top = Node(data, self._top)
        self._size += 1

    def pop(self) -> object:
        """Pop and return the most recent entry from the top of the stack."""
        if self._top is None:
            raise IndexError("Cannot pop from an empty Stack.")
        removed = self._top
        self._top = removed.next
        removed.next = None
        self._size -= 1
        return removed.data

    def peek(self) -> object:
        """Inspect the top entry without popping it from the stack."""
        if self._top is None:
            raise IndexError("Cannot peek into an empty Stack.")
        return self._top.data

    def traverse_top_to_bottom(self) -> FixedArray:
        """Traverse nodes from `_top` down to the bottom for trace/display."""
        if self._top is None:
            return FixedArray(1)
        snapshot = FixedArray(self._size)
        current = self._top
        while current is not None:
            snapshot.add(current.data)
            current = current.next
        return snapshot

    def __repr__(self) -> str:
        """Return a readable summary of the missed-turn stack."""
        if self._top is None:
            return "Stack(size=0, top=None)"
        return f"Stack(size={self._size}, top={self._top.data!r})"
