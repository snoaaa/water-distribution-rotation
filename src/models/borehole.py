"""Borehole domain model tracking water availability and shortage pauses."""

from __future__ import annotations

from src.config import BOREHOLE_ACTIVE, BOREHOLE_DRY


class Borehole:
    """Village borehole state (ACTIVE vs. DRY/paused during shortage)."""

    def __init__(self, name: str = "Far North Village Borehole") -> None:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("name must be a non-empty string.")
        self.name: str = name.strip()
        self.state: str = BOREHOLE_ACTIVE
        self.paused: bool = False

    def is_active(self) -> bool:
        return self.state == BOREHOLE_ACTIVE and not self.paused

    def is_paused(self) -> bool:
        return self.paused

    def trigger_shortage(self) -> None:
        self.state = BOREHOLE_DRY
        self.paused = True

    def restore_water(self) -> None:
        self.state = BOREHOLE_ACTIVE
        self.paused = False

    def dispense_slot(self, liters: int) -> int:
        """Dispense `liters` when active, or return 0 when dry/paused."""
        if isinstance(liters, bool) or not isinstance(liters, int):
            raise TypeError("liters must be an integer.")
        if liters <= 0:
            raise ValueError("liters must be greater than zero.")
        if not self.is_active():
            return 0
        return liters

    def __repr__(self) -> str:
        return f"Borehole(name={self.name!r}, state={self.state!r}, paused={self.paused})"
