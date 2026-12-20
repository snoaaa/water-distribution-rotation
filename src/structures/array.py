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
        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise TypeError("capacity must be an integer.")
        if capacity <= 0:
            raise ValueError("capacity must be greater than zero.")
        self._capacity: int = capacity
        self._slots: list[object] = [None] * capacity
        self._size: int = 0

    def capacity(self) -> int:
        """Return the maximum number of items this array can store."""
        return self._capacity

    def size(self) -> int:
        """Return the current number of stored elements."""
        return self._size

    def is_empty(self) -> bool:
        """Return True if no elements are currently stored."""
        return self._size == 0

    def is_full(self) -> bool:
        """Return True if the array has reached its fixed capacity."""
        return self._size == self._capacity

    def _validate_index(self, index: int) -> None:
        if isinstance(index, bool) or not isinstance(index, int):
            raise TypeError("index must be an integer.")
        if index < 0 or index >= self._size:
            raise IndexError("Index out of bounds for FixedArray.")

    def add(self, item: object) -> None:
        """Insert an item at the next free index without using list.append()."""
        if self._size >= self._capacity:
            raise OverflowError("FixedArray has reached its maximum capacity.")
        self._slots[self._size] = item
        self._size += 1

    def get(self, index: int) -> object:
        """Retrieve the item stored at `index` with manual bounds validation."""
        self._validate_index(index)
        return self._slots[index]

    def set(self, index: int, item: object) -> None:
        """Replace the item stored at `index` with manual bounds validation."""
        self._validate_index(index)
        self._slots[index] = item

    def index_of(self, target: object) -> int:
        """Return the index of `target` via linear scan, or -1 if absent."""
        for index in range(self._size):
            if self._slots[index] == target:
                return index
        return -1

    def __repr__(self) -> str:
        """Return a readable debug summary of the fixed array."""
        return f"FixedArray(size={self._size}, capacity={self._capacity})"
