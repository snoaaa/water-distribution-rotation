"""Borehole domain model tracking water availability and shortage pauses."""

from __future__ import annotations


class Borehole:
    """Models the village borehole state (active vs. dried/paused during shortage).

    System Requirement (Project 3):
        Must handle water shortage: if the borehole dries, pause the queue
        without discarding family positions or missed-turn history.
    """

    def __init__(self, name: str = "Far North Village Borehole") -> None:
        """Initialize borehole as active and not paused."""
        raise NotImplementedError("TODO: Initialize borehole name, water state, and pause flag.")

    def is_active(self) -> bool:
        """Return True if the borehole currently has water to distribute."""
        raise NotImplementedError("TODO: Check whether operational state is ACTIVE.")

    def is_paused(self) -> bool:
        """Return True if queue rotation is currently paused due to shortage."""
        raise NotImplementedError("TODO: Return current shortage pause state.")

    def trigger_shortage(self) -> None:
        """Mark the borehole as DRY and pause the distribution queue."""
        raise NotImplementedError("TODO: Set state to DRY and set paused flag to True.")

    def restore_water(self) -> None:
        """Restore borehole water availability and unpause queue rotation."""
        raise NotImplementedError("TODO: Set state to ACTIVE and set paused flag to False.")

    def dispense_slot(self, liters: int) -> int:
        """Dispense one water slot (20L) if active; reject or return 0 when dry."""
        raise NotImplementedError("TODO: Verify borehole is active before dispensing liters.")

    def __repr__(self) -> str:
        """Return a human-readable borehole status string."""
        raise NotImplementedError("TODO: Return formatted Borehole status string.")
