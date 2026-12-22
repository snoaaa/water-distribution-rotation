"""Project-wide specification constants for the Village Borehole rotation system."""

from __future__ import annotations

TOTAL_FAMILIES: int = 100
WATER_SLOT_LITERS: int = 20
SIMULATION_DAYS: int = 7
TURNS_PER_DAY: int = 3

BOREHOLE_ACTIVE: str = "ACTIVE"
BOREHOLE_DRY: str = "DRY"

FAMILY_WAITING: str = "WAITING"
FAMILY_SERVED: str = "SERVED"
FAMILY_MISSED: str = "MISSED"

TURN_SERVED: str = "SERVED"
TURN_MISSED: str = "MISSED"
TURN_PAUSED_SHORTAGE: str = "PAUSED_SHORTAGE"
TURN_RECOVERED: str = "RECOVERED"
TURN_EMPTY_QUEUE: str = "EMPTY_QUEUE"
