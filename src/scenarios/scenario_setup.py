"""Shared setup for the key scenarios: 100 families queued at an active borehole."""

from __future__ import annotations

from src.config import TOTAL_FAMILIES
from src.models.borehole import Borehole
from src.services.family_registry import FamilyRegistry
from src.services.rotation_manager import RotationManager
from src.services.simulation import DistributionSimulation


def build_default_simulation() -> DistributionSimulation:
    registry = FamilyRegistry()
    registry.initialize_default_families(TOTAL_FAMILIES)
    manager = RotationManager(registry, Borehole())
    manager.load_families_into_queue()
    return DistributionSimulation(manager)


def queue_rear_family_id(manager: RotationManager) -> int | str | None:
    rear = manager.peek_rear_family()
    return None if rear is None else rear.family_id
