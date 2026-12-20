"""Singly LinkedList implemented from scratch using Node pointers."""

from __future__ import annotations

from src.structures.node import Node


class LinkedList:
    """Pointer-based singly linked list."""

    def __init__(self) -> None:
        self._head: Node | None = None
        self._tail: Node | None = None
        self._size: int = 0

    def is_empty(self) -> bool:
        return self._head is None

    def size(self) -> int:
        return self._size

    def insert_front(self, data: object) -> None:
        new_node = Node(data, self._head)
        self._head = new_node
        if self._tail is None:
            self._tail = new_node
        self._size += 1

    def insert_rear(self, data: object) -> None:
        new_node = Node(data)
        if self._tail is None:
            self._head = new_node
            self._tail = new_node
        else:
            self._tail.next = new_node
            self._tail = new_node
        self._size += 1

    def remove_front(self) -> object:
        if self._head is None:
            raise IndexError("Cannot remove from an empty LinkedList.")
        removed = self._head
        self._head = removed.next
        removed.next = None
        if self._head is None:
            self._tail = None
        self._size -= 1
        return removed.data

    def peek_front(self) -> object:
        if self._head is None:
            raise IndexError("Cannot peek into an empty LinkedList.")
        return self._head.data

    def find(self, target: object) -> Node | None:
        current = self._head
        while current is not None:
            if current.data == target:
                return current
            current = current.next
        return None

    def remove_value(self, target: object) -> bool:
        previous: Node | None = None
        current = self._head
        while current is not None:
            if current.data == target:
                if previous is None:
                    self._head = current.next
                else:
                    previous.next = current.next
                if current is self._tail:
                    self._tail = previous
                current.next = None
                self._size -= 1
                return True
            previous = current
            current = current.next
        return False

    def __repr__(self) -> str:
        if self._head is None:
            return "LinkedList(empty)"

        def _iter_reprs():
            current = self._head
            while current is not None:
                yield repr(current.data)
                current = current.next

        return f"LinkedList({' -> '.join(_iter_reprs())})"
