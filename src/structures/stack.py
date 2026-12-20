"""Pointer-based LIFO Stack implemented from scratch for missed turns."""

from __future__ import annotations

from src.structures.array import FixedArray
from src.structures.node import Node


class Stack:
    """Last-In, First-Out stack backed by linked Node pointers."""

    def __init__(self) -> None:
        self._top: Node | None = None
        self._size: int = 0

    def is_empty(self) -> bool:
        return self._top is None

    def size(self) -> int:
        return self._size

    def push(self, data: object) -> None:
        self._top = Node(data, self._top)
        self._size += 1

    def pop(self) -> object:
        if self._top is None:
            raise IndexError("Cannot pop from an empty Stack.")
        removed = self._top
        self._top = removed.next
        removed.next = None
        self._size -= 1
        return removed.data

    def peek(self) -> object:
        if self._top is None:
            raise IndexError("Cannot peek into an empty Stack.")
        return self._top.data

    def traverse_top_to_bottom(self) -> FixedArray:
        """Return a non-destructive FixedArray snapshot from `_top` downwards."""
        if self._top is None:
            return FixedArray(1)
        snapshot = FixedArray(self._size)
        current = self._top
        while current is not None:
            snapshot.add(current.data)
            current = current.next
        return snapshot

    def __repr__(self) -> str:
        if self._top is None:
            return "Stack(size=0, top=None)"
        return f"Stack(size={self._size}, top={self._top.data!r})"
