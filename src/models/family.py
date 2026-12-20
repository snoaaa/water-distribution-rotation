"""Family domain model representing one of the 100 village households."""

from __future__ import annotations

from src.config import FAMILY_MISSED, FAMILY_SERVED, FAMILY_WAITING


class Family:
    """Village household registered for borehole water rotation."""

    def __init__(
        self,
        family_id: int | str,
        head_name: str,
        quarter: str = "",
    ) -> None:
        if isinstance(family_id, bool) or not isinstance(family_id, (int, str)):
            raise TypeError("family_id must be a positive integer or non-empty string.")
        if isinstance(family_id, int):
            if family_id <= 0:
                raise ValueError("Numeric family_id must be greater than zero.")
            normalized_id: int | str = family_id
        else:
            normalized_id = family_id.strip()
            if not normalized_id:
                raise ValueError("family_id must not be empty.")

        if not isinstance(head_name, str) or not head_name.strip():
            raise ValueError("head_name must be a non-empty string.")
        if not isinstance(quarter, str):
            raise TypeError("quarter must be a string.")

        self.family_id: int | str = normalized_id
        self.head_name: str = head_name.strip()
        self.quarter: str = quarter.strip()
        self.total_liters_received: int = 0
        self.turns_served: int = 0
        self.turns_missed: int = 0
        self.status: str = FAMILY_WAITING

    def record_served(self, liters: int) -> None:
        if isinstance(liters, bool) or not isinstance(liters, int):
            raise TypeError("liters must be an integer.")
        if liters <= 0:
            raise ValueError("liters must be greater than zero.")
        self.total_liters_received += liters
        self.turns_served += 1
        self.status = FAMILY_SERVED

    def record_missed(self) -> None:
        self.turns_missed += 1
        self.status = FAMILY_MISSED

    def __repr__(self) -> str:
        quarter_part = f", quarter={self.quarter!r}" if self.quarter else ""
        return (
            f"Family(id={self.family_id!r}, head_name={self.head_name!r}"
            f"{quarter_part}, status={self.status!r}, "
            f"liters={self.total_liters_received}, "
            f"served={self.turns_served}, missed={self.turns_missed})"
        )
