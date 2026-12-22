"""Shared setup for the key scenarios: 100 families queued at an active borehole."""

from __future__ import annotations

from src.config import TOTAL_FAMILIES
from src.models.borehole import Borehole
from src.services.family_registry import FamilyRegistry
from src.services.rotation_manager import RotationManager
from src.services.simulation import DistributionSimulation


def build_default_simulation() -> DistributionSimulation:
    """Register 100 families, load them into the rotation queue, and wrap a 7x3 simulation."""
    registry = FamilyRegistry()
    registry.initialize_default_families(TOTAL_FAMILIES)
    manager = RotationManager(registry, Borehole())
    manager.load_families_into_queue()
    return DistributionSimulation(manager)


def queue_rear_family_id(manager: RotationManager) -> int | str | None:
    snapshot = manager.get_queue_snapshot()
    if snapshot.is_empty():
        return None
    return snapshot.get(snapshot.size() - 1).family_id
