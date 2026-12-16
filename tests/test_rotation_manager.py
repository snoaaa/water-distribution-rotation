"""Unit tests for RotationManager, FamilyRegistry, and Borehole shortage handling."""

from __future__ import annotations

import unittest

from src.models.borehole import Borehole  # noqa: F401
from src.models.family import Family  # noqa: F401
from src.services.family_registry import FamilyRegistry  # noqa: F401
from src.services.rotation_manager import RotationManager  # noqa: F401


@unittest.skip("Skeleton test — implement alongside src/services/rotation_manager.py")
class TestRotationManager(unittest.TestCase):
    """Test cases for 20L slot rotation, missed turns, and borehole pause/resume."""

    def test_load_100_families_into_circular_queue(self) -> None:
        """Verify all 100 registered families enter the circular queue in order."""

    def test_serve_turn_dispenses_20l_and_rotates_family(self) -> None:
        """Verify served family gets 20L and moves to the back of the queue."""

    def test_missed_turn_pushes_family_to_stack(self) -> None:
        """Verify absent family is recorded onto the missed-turn Stack."""

    def test_shortage_pauses_queue_without_losing_order(self) -> None:
        """Verify dry borehole blocks rotation and preserves queue/stack state."""
