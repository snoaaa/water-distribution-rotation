"""Fixed-capacity Array structure implemented from scratch without list.append()."""

from __future__ import annotations


class FixedArray:
    """Fixed-size contiguous array holding up to `capacity` elements."""

    def __init__(self, capacity: int) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise TypeError("capacity must be an integer.")
        if capacity <= 0:
            raise ValueError("capacity must be greater than zero.")
        self._capacity: int = capacity
        self._slots: list[object] = [None] * capacity
        self._size: int = 0

    def capacity(self) -> int:
        return self._capacity

    def size(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self._size == 0

    def is_full(self) -> bool:
        return self._size == self._capacity

    def _validate_index(self, index: int) -> None:
        if isinstance(index, bool) or not isinstance(index, int):
            raise TypeError("index must be an integer.")
        if index < 0 or index >= self._size:
            raise IndexError("Index out of bounds for FixedArray.")

    def add(self, item: object) -> None:
        if self._size >= self._capacity:
            raise OverflowError("FixedArray has reached its maximum capacity.")
        self._slots[self._size] = item
        self._size += 1

    def get(self, index: int) -> object:
        self._validate_index(index)
        return self._slots[index]

    def set(self, index: int, item: object) -> None:
        self._validate_index(index)
        self._slots[index] = item

    def index_of(self, target: object) -> int:
        for index in range(self._size):
            if self._slots[index] == target:
                return index
        return -1

    def __repr__(self) -> str:
        return f"FixedArray(size={self._size}, capacity={self._capacity})"
