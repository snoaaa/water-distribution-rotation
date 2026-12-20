"""Singly-linked Node building block for LinkedList, CircularQueue, and Stack."""

from __future__ import annotations


class Node:
    """Single element linked by reference to the next Node."""

    def __init__(self, data: object, next_node: Node | None = None) -> None:
        if next_node is not None and not isinstance(next_node, Node):
            raise TypeError("next_node must be a Node instance or None.")
        self.data: object = data
        self.next: Node | None = next_node

    def __repr__(self) -> str:
        # Avoid recursing into self.next on circular links
        next_state = "Node(...)" if self.next is not None else "None"
        return f"Node(data={self.data!r}, next={next_state})"
