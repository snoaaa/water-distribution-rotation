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
        raise NotImplementedError("TODO: Initialize _top = None and _size = 0.")

    def is_empty(self) -> bool:
        """Return True when the stack contains no missed-turn records."""
        raise NotImplementedError("TODO: Return whether _top is None.")

    def size(self) -> int:
        """Return the number of entries currently on the stack."""
        raise NotImplementedError("TODO: Return _size.")

    def push(self, data: object) -> None:
        """Push a missed-turn entry onto the top of the stack via Node linking."""
        raise NotImplementedError("TODO: Create Node(data, _top) and update _top.")

    def pop(self) -> object:
        """Pop and return the most recent entry from the top of the stack."""
        raise NotImplementedError("TODO: Unlink _top, advance _top = _top.next, return data.")

    def peek(self) -> object:
        """Inspect the top entry without popping it from the stack."""
        raise NotImplementedError("TODO: Return _top.data or raise IndexError if empty.")

    def traverse_top_to_bottom(self) -> FixedArray:
        """Traverse nodes from `_top` down to the bottom for trace/display."""
        raise NotImplementedError("TODO: Walk _top pointers to inspect stack state safely.")

    def __repr__(self) -> str:
        """Return a readable summary of the missed-turn stack."""
        raise NotImplementedError("TODO: Format Stack size and top overview.")
