"""Pure geometry helpers for the queue line and the 10 x 10 family board (no tkinter needed)."""

from __future__ import annotations

import math


def grid_cell(index: int, columns: int) -> tuple[int, int]:
    """(row, column) of `index` in a grid filled left to right, top to bottom."""
    if isinstance(index, bool) or not isinstance(index, int) or index < 0:
        raise ValueError("index must be a non-negative integer.")
    if isinstance(columns, bool) or not isinstance(columns, int) or columns <= 0:
        raise ValueError("columns must be a positive integer.")
    row = index // columns
    return row, index - row * columns


def cell_index_at(
    x: float, y: float, origin: tuple[float, float], cell_size: tuple[float, float], columns: int, count: int,
) -> int:
    """Grid index under the point (x, y), or -1 when the point is outside every used cell."""
    left, top = origin
    cell_width, cell_height = cell_size
    if x < left or y < top:
        return -1
    column = int((x - left) // cell_width)
    row = int((y - top) // cell_height)
    if column >= columns:
        return -1
    index = row * columns + column
    return index if index < count else -1


def line_slot(index: int, count: int, front_shown: int, first_x: float, step: float,
              ellipsis_x: float, rear_x: float) -> tuple[float, bool]:
    """x position of queue position `index` on the line, and whether its card is drawn.

    Short queues show every card; longer ones show the first `front_shown`, an ellipsis, then the rear.
    """
    if count <= front_shown + 1 or index < front_shown:
        return first_x + index * step, True
    if index == count - 1:
        return rear_x, True
    return ellipsis_x, False


def arc_offset(t: float, height: float) -> float:
    """Vertical lift of a hop: 0 at both ends and `-height` (upwards on screen) halfway."""
    return -height * math.sin(math.pi * t)
