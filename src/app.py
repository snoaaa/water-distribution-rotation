"""Application bootstrap and high-level wiring."""

from __future__ import annotations

from src.cli.menu import ConsoleMenu


def create_application() -> ConsoleMenu:
    """Assemble core structures, services, and console menu dependencies.

    Returns:
        Configured ConsoleMenu application runner ready to start.
    """
    raise NotImplementedError("TODO: Wire FixedArray, CircularQueue, Stack, services, and CLI menu.")


def main() -> None:
    """Start the offline Water Distribution Rotation console application."""
    raise NotImplementedError("TODO: Initialize application and launch the interactive console menu.")
