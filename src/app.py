"""Application bootstrap and high-level wiring (console by default, optional --gui window)."""

from __future__ import annotations

import sys

from src.cli.menu import ConsoleMenu
from src.models.borehole import Borehole
from src.services.family_registry import FamilyRegistry
from src.services.rotation_manager import RotationManager
from src.services.simulation import DistributionSimulation

GUI_FLAG = "--gui"
USAGE = "Usage: python main.py          (offline console menu)\n       python main.py --gui    (offline desktop window)"


def create_services() -> tuple[RotationManager, DistributionSimulation]:
    """Wire an empty registry, an active borehole, and the rotation and simulation services."""
    rotation_manager = RotationManager(FamilyRegistry(), Borehole())
    return rotation_manager, DistributionSimulation(rotation_manager)


def create_application() -> ConsoleMenu:
    rotation_manager, simulation = create_services()
    return ConsoleMenu(rotation_manager, simulation)


def run_console() -> None:
    menu = create_application()
    try:
        menu.run()
    except KeyboardInterrupt:
        print("\n  > Interrupted - water rotation closed.")


def run_gui() -> None:
    """Open the tkinter window; tkinter is imported here so the console never depends on it."""
    try:
        import tkinter

        from src.gui.window import launch_window
    except ImportError:
        print("  > tkinter is not available in this Python installation. Use: python main.py")
        return

    rotation_manager, simulation = create_services()
    try:
        launch_window(rotation_manager, simulation)
    except tkinter.TclError as error:
        print(f"  > Could not open a window ({error}). Use the console instead: python main.py")


def main(argv: tuple[str, ...] | list[str] | None = None) -> None:
    arguments = tuple(sys.argv[1:] if argv is None else argv)
    if not arguments:
        run_console()
    elif arguments == (GUI_FLAG,):
        run_gui()
    else:
        print(USAGE)
