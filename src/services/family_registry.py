"""Service managing the FixedArray of 100 registered village families."""

from __future__ import annotations

from src.config import TOTAL_FAMILIES
from src.models.family import Family
from src.structures.array import FixedArray


class FamilyRegistry:
    """Stores and indexes the 100 village families using a custom FixedArray."""

    def __init__(self, capacity: int = TOTAL_FAMILIES) -> None:
        """Create a FixedArray backing store for village families."""
        raise NotImplementedError("TODO: Initialize FixedArray(capacity) to hold Family objects.")

    def register_family(self, family: Family) -> None:
        """Add a single family to the FixedArray if capacity permits."""
        raise NotImplementedError("TODO: Validate uniqueness/capacity and add to FixedArray.")

    def initialize_default_families(self, count: int = TOTAL_FAMILIES) -> None:
        """Populate default family records up to `count` (default 100)."""
        raise NotImplementedError("TODO: Create and register `count` Family records sequentially.")

    def get_family_by_index(self, index: int) -> Family:
        """Retrieve a family at a given FixedArray index."""
        raise NotImplementedError("TODO: Delegate index lookup to FixedArray.get(index).")

    def find_family_by_id(self, family_id: int | str) -> Family | None:
        """Search the FixedArray linearly by `family_id`."""
        raise NotImplementedError("TODO: Scan FixedArray slots and return matching Family or None.")

    def total_registered(self) -> int:
        """Return the number of currently registered families."""
        raise NotImplementedError("TODO: Return FixedArray.size().")

    def get_all_families(self) -> FixedArray:
        """Return the underlying FixedArray of registered families."""
        raise NotImplementedError("TODO: Return FixedArray reference.")
