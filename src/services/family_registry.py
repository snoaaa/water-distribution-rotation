"""Service managing the FixedArray of 100 registered village families."""

from __future__ import annotations

from src.config import TOTAL_FAMILIES
from src.models.family import Family
from src.structures.array import FixedArray


class FamilyRegistry:
    """Stores and indexes the 100 village families using a custom FixedArray."""

    def __init__(self, capacity: int = TOTAL_FAMILIES) -> None:
        self._families: FixedArray = FixedArray(capacity)
        self._families_by_id: dict[int | str, Family] = {}

    def register_family(self, family: Family) -> None:
        """Add a unique family; FixedArray raises OverflowError when full."""
        if not isinstance(family, Family):
            raise TypeError("family must be a Family instance.")
        if family.family_id in self._families_by_id:
            raise ValueError(f"family_id {family.family_id!r} is already registered.")
        self._families.add(family)
        self._families_by_id[family.family_id] = family

    def initialize_default_families(self, count: int = TOTAL_FAMILIES) -> None:
        if isinstance(count, bool) or not isinstance(count, int):
            raise TypeError("count must be an integer.")
        if count <= 0:
            raise ValueError("count must be greater than zero.")
        if self._families.size() + count > self._families.capacity():
            raise OverflowError("Not enough registry capacity for the requested families.")

        for number in range(1, count + 1):
            family_id = f"FAM-{number:03d}"
            self.register_family(Family(family_id, f"Head of {family_id}"))

    def get_family_by_index(self, index: int) -> Family:
        return self._families.get(index)

    def find_family_by_id(self, family_id: int | str) -> Family | None:
        # Reject booleans because Python treats True == 1 in dict lookups
        if isinstance(family_id, bool):
            return None
        return self._families_by_id.get(family_id)

    def total_registered(self) -> int:
        return self._families.size()

    def get_all_families(self) -> FixedArray:
        return self._families
