"""Domain record models for turn trace events and simulation summaries."""

from __future__ import annotations


def _validate_non_negative_int(name: str, value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer.")
    if value < 0:
        raise ValueError(f"{name} cannot be negative.")
    return value


class TurnRecord:
    """Record capturing the outcome of a single rotation turn."""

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
        if not isinstance(outcome, str) or not outcome.strip():
            raise ValueError("outcome must be a non-empty string.")
        if not isinstance(borehole_state, str) or not borehole_state.strip():
            raise ValueError("borehole_state must be a non-empty string.")
        if not isinstance(note, str):
            raise TypeError("note must be a string.")

        self.day: int = _validate_non_negative_int("day", day)
        self.turn_number: int = _validate_non_negative_int("turn_number", turn_number)
        self.family_id: int | str | None = family_id
        self.outcome: str = outcome.strip()
        self.liters_dispensed: int = _validate_non_negative_int(
            "liters_dispensed",
            liters_dispensed,
        )
        self.borehole_state: str = borehole_state.strip()
        self.note: str = note

    def __repr__(self) -> str:
        note_part = f", note={self.note!r}" if self.note else ""
        return (
            f"TurnRecord(day={self.day}, turn={self.turn_number}, "
            f"family_id={self.family_id!r}, outcome={self.outcome!r}, "
            f"liters={self.liters_dispensed}, "
            f"borehole={self.borehole_state!r}{note_part})"
        )


class SimulationSummary:
    """Aggregated totals for a multi-day distribution simulation or scenario."""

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
        self.days_simulated: int = _validate_non_negative_int(
            "days_simulated",
            days_simulated,
        )
        self.turns_executed: int = _validate_non_negative_int(
            "turns_executed",
            turns_executed,
        )
        self.total_liters_dispensed: int = _validate_non_negative_int(
            "total_liters_dispensed",
            total_liters_dispensed,
        )
        self.turns_served: int = _validate_non_negative_int("turns_served", turns_served)
        self.turns_missed: int = _validate_non_negative_int("turns_missed", turns_missed)
        self.shortage_pauses: int = _validate_non_negative_int(
            "shortage_pauses",
            shortage_pauses,
        )
        self.remaining_missed_stack_size: int = _validate_non_negative_int(
            "remaining_missed_stack_size",
            remaining_missed_stack_size,
        )

    def __repr__(self) -> str:
        return (
            f"SimulationSummary(days={self.days_simulated}, "
            f"turns={self.turns_executed}, liters={self.total_liters_dispensed}, "
            f"served={self.turns_served}, missed={self.turns_missed}, "
            f"pauses={self.shortage_pauses}, "
            f"missed_stack={self.remaining_missed_stack_size})"
        )
