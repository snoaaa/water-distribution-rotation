"""Unit tests for Family, Borehole, TurnRecord, and SimulationSummary models."""

from __future__ import annotations

import unittest

from src.models.borehole import Borehole  # noqa: F401
from src.models.family import Family  # noqa: F401
from src.models.records import SimulationSummary, TurnRecord  # noqa: F401


@unittest.skip("Skeleton test — implement alongside src/models/")
class TestModels(unittest.TestCase):
    """Test cases for domain entities and turn/simulation record models."""

    def test_family_record_served_updates_liters_and_count(self) -> None:
        """Verify serving 20L increments total_liters_received and turns_served."""

    def test_family_record_missed_updates_missed_counter(self) -> None:
        """Verify missing a turn increments turns_missed and sets MISSED status."""

    def test_borehole_shortage_pauses_and_prevents_dispensing(self) -> None:
        """Verify trigger_shortage sets DRY/paused and restore_water restores ACTIVE."""
