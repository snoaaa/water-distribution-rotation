"""Singly-linked Node building block for LinkedList, CircularQueue, and Stack."""

from __future__ import annotations


class Node:
    """Represents a single element linked by reference to the next Node.

    Attributes:
        data: Payload stored inside the node (e.g., a Family instance).
        next: Pointer/reference to the following Node, or None.
    """

    def __init__(self, data: object, next_node: Node | None = None) -> None:
        """Initialize a node holding data and an optional next reference."""
        if next_node is not None and not isinstance(next_node, Node):
            raise TypeError("next_node must be a Node instance or None.")
        self.data: object = data
        self.next: Node | None = next_node

    def __repr__(self) -> str:
        """Return a readable debug representation of the node."""
        # Do not recurse into self.next so circular links cannot loop forever
        next_state = "Node(...)" if self.next is not None else "None"
        return f"Node(data={self.data!r}, next={next_state})"
