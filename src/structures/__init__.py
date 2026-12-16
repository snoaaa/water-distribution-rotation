"""Custom pointer-based data structures implemented from scratch.

Global Rule Compliance:
- Do NOT use list.append(), collections.deque, queue.Queue, stack libraries, or sort().
- Implement CircularQueue using linked Node pointers (NO modulo index trick).
"""

from __future__ import annotations

from src.structures.array import FixedArray
from src.structures.circular_queue import CircularQueue
from src.structures.linked_list import LinkedList
from src.structures.node import Node
from src.structures.stack import Stack

__all__ = [
    "Node",
    "FixedArray",
    "LinkedList",
    "CircularQueue",
    "Stack",
]
