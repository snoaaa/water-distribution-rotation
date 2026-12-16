"""Domain record models for turn trace events and simulation summaries."""

from __future__ import annotations


class TurnRecord:
    """Immutable-style record describing the outcome of a single rotation turn.

    Attributes:
        day: Simulation day index (1-based, or 0 for manual interactive turns).
        turn_number: Turn slot within the day (1..3, or sequential step).
        family_id: Identifier of the affected family, or None if paused/empty.
        outcome: Outcome constant from `src.config` (e.g., SERVED, MISSED, PAUSED_SHORTAGE).
        liters_dispensed: Liters allocated in this turn (20 or 0).
        borehole_state: Borehole state during the turn (ACTIVE or DRY).
        note: Optional human-readable trace note.
    """

    def __init__(
        self,
        day: int,
        turn_number: int,
        family_id: int | str | None,
        outcome: str,
        liters_dispensed: int,
        borehole_state: str,
        note: str = "",
    ) -> None:
        """Initialize a turn event record."""
        raise NotImplementedError("TODO: Store turn record attributes for tracing and reporting.")

    def __repr__(self) -> str:
        """Return a readable one-line trace summary of the turn."""
        raise NotImplementedError("TODO: Return formatted TurnRecord summary.")


class SimulationSummary:
    """Aggregated counters produced by a multi-day distribution simulation or scenario.

    Attributes:
        days_simulated: Total days executed.
        turns_executed: Total turn slots attempted.
        total_liters_dispensed: Total liters of water distributed.
        turns_served: Count of turns where a family received 20L.
        turns_missed: Count of turns pushed onto the missed-turn Stack.
        shortage_pauses: Count of turns blocked while borehole was DRY.
        remaining_missed_stack_size: Number of unresolved entries on the missed Stack.
    """

    def __init__(
        self,
        days_simulated: int,
        turns_executed: int,
        total_liters_dispensed: int,
        turns_served: int,
        turns_missed: int,
        shortage_pauses: int,
        remaining_missed_stack_size: int,
    ) -> None:
        """Initialize simulation summary totals."""
        raise NotImplementedError("TODO: Store aggregated simulation summary counts.")

    def __repr__(self) -> str:
        """Return a readable multi-field simulation summary string."""
        raise NotImplementedError("TODO: Return formatted SimulationSummary.")
