"""Project-wide specification constants for the Village Borehole rotation system.

Values reflect the baseline constraints defined in the course specification:
- 100 registered families
- 20 liters allocated per family turn
- 7-day simulation window with 3 turns per day
"""

from __future__ import annotations

TOTAL_FAMILIES: int = 100
WATER_SLOT_LITERS: int = 20
SIMULATION_DAYS: int = 7
TURNS_PER_DAY: int = 3

# Borehole operational states
BOREHOLE_ACTIVE: str = "ACTIVE"
BOREHOLE_DRY: str = "DRY"

# Family turn states
FAMILY_WAITING: str = "WAITING"
FAMILY_SERVED: str = "SERVED"
FAMILY_MISSED: str = "MISSED"

# Turn execution outcomes
TURN_SERVED: str = "SERVED"
TURN_MISSED: str = "MISSED"
TURN_PAUSED_SHORTAGE: str = "PAUSED_SHORTAGE"
TURN_RECOVERED: str = "RECOVERED"
TURN_EMPTY_QUEUE: str = "EMPTY_QUEUE"
