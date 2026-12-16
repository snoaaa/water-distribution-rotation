"""Family domain model representing one of the 100 village households."""

from __future__ import annotations


class Family:
    """Represents a village family registered for borehole water rotation.

    Attributes:
        family_id: Unique family identifier (e.g., 1..100 or "FAM-001").
        head_name: Name of the family representative.
        quarter: Village quarter/zone (optional customization <= 20%).
        total_liters_received: Cumulative liters received across turns.
        turns_served: Number of completed 20L water turns.
        turns_missed: Number of missed turns pushed to the missed Stack.
        status: Current turn status (e.g., WAITING, SERVED, MISSED).
    """

    def __init__(
        self,
        family_id: int | str,
        head_name: str,
        quarter: str = "",
    ) -> None:
        """Initialize a family record with zeroed water/turn counters."""
        raise NotImplementedError("TODO: Assign family identity and default counters/status.")

    def record_served(self, liters: int) -> None:
        """Update counters when this family receives a 20L water slot."""
        raise NotImplementedError("TODO: Increment total_liters_received, turns_served, and status.")

    def record_missed(self) -> None:
        """Update counters when this family misses their assigned turn."""
        raise NotImplementedError("TODO: Increment turns_missed and mark status as MISSED.")

    def __repr__(self) -> str:
        """Return a clear, human-readable summary for tracing and menus."""
        raise NotImplementedError("TODO: Return formatted Family summary string.")
