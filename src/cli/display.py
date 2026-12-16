"""Console formatting and display helpers for offline menus and trace output."""

from __future__ import annotations

from src.models.borehole import Borehole
from src.models.records import SimulationSummary, TurnRecord
from src.services.rotation_manager import RotationManager


def show_banner() -> None:
    """Display the application title banner."""
    raise NotImplementedError("TODO: Print Village Borehole Water Distribution Rotation banner.")


def show_main_menu() -> None:
    """Display numbered menu actions for the offline console application."""
    raise NotImplementedError(
        "TODO: Print menu options (load families, serve turn, mark missed, "
        "recover missed, toggle shortage, trace cycle, run 7-day simulation, scenarios, exit)."
    )


def display_borehole_status(borehole: Borehole) -> None:
    """Print current borehole operational state (ACTIVE or DRY/PAUSED)."""
    raise NotImplementedError("TODO: Render Borehole state summary.")


def display_queue_state(manager: RotationManager) -> None:
    """Print the current CircularQueue order from front to rear."""
    raise NotImplementedError("TODO: Display queue snapshot from manager.get_queue_snapshot().")


def display_missed_stack(manager: RotationManager) -> None:
    """Print the current missed-turn Stack from top to bottom."""
    raise NotImplementedError("TODO: Display stack snapshot from manager.get_missed_stack_snapshot().")


def display_turn_record(record: TurnRecord) -> None:
    """Print the outcome of a single rotation turn event."""
    raise NotImplementedError("TODO: Format and print TurnRecord details.")


def display_simulation_report(report: SimulationSummary) -> None:
    """Render the multi-day simulation report in a clean console table."""
    raise NotImplementedError("TODO: Format and print daily/7-day distribution totals.")
