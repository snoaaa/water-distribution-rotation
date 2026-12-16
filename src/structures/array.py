"""Fixed-capacity Array structure implemented from scratch without list.append()."""

from __future__ import annotations


class FixedArray:
    """Fixed-size contiguous slot array (used to hold the 100 village families).

    Constraints:
        - Pre-allocate fixed storage (e.g., [None] * capacity).
        - Do NOT call list.append(), list.pop(), or sort()/sorted().
    """

    def __init__(self, capacity: int) -> None:
        """Allocate fixed storage for up to `capacity` items."""
        raise NotImplementedError("TODO: Validate capacity and allocate fixed backing slots.")

    def capacity(self) -> int:
        """Return the maximum number of items this array can store."""
        raise NotImplementedError("TODO: Return fixed array capacity.")

    def size(self) -> int:
        """Return the current number of stored elements."""
        raise NotImplementedError("TODO: Return active element count.")

    def is_empty(self) -> bool:
        """Return True if no elements are currently stored."""
        raise NotImplementedError("TODO: Check if size == 0.")

    def is_full(self) -> bool:
        """Return True if the array has reached its fixed capacity."""
        raise NotImplementedError("TODO: Check if size == capacity.")

    def add(self, item: object) -> None:
        """Insert an item at the next free index without using list.append()."""
        raise NotImplementedError("TODO: Check bounds/capacity, place item at _size, increment _size.")

    def get(self, index: int) -> object:
        """Retrieve the item stored at `index` with manual bounds validation."""
        raise NotImplementedError("TODO: Validate 0 <= index < _size and return item.")

    def set(self, index: int, item: object) -> None:
        """Replace the item stored at `index` with manual bounds validation."""
        raise NotImplementedError("TODO: Validate 0 <= index < _size and overwrite slot.")

    def index_of(self, target: object) -> int:
        """Return the index of `target` via linear scan, or -1 if absent."""
        raise NotImplementedError("TODO: Scan indices 0.._size-1 and return matching index or -1.")

    def __repr__(self) -> str:
        """Return a readable debug summary of the fixed array."""
        raise NotImplementedError("TODO: Return FixedArray size/capacity summary string.")
