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
        raise NotImplementedError("TODO: Store data and next_node pointer on this Node.")

    def __repr__(self) -> str:
        """Return a readable debug representation of the node."""
        raise NotImplementedError("TODO: Return string representation of Node.")
