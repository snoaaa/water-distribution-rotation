"""Interactive offline console menu controller.

Planned menu options:
    1. Initialize / view 100 registered families
    2. Serve next 20L water turn (CircularQueue rotation)
    3. Record missed turn (push front family to Stack)
    4. Recover missed turn (pop from Stack)
    5. Trigger / resolve borehole water shortage (pause/resume queue)
    6. Trace full CircularQueue cycle & view missed-turn Stack
    7. Run 7-day x 3-turns/day simulation
    8. Run Key Scenario 1 (Normal 7-day cycle)
    9. Run Key Scenario 2 (Water shortage pause & resume)
    0. Exit
"""

from __future__ import annotations

from src.cli import display  # noqa: F401
from src.scenarios import run_scenario_normal_cycle, run_scenario_water_shortage  # noqa: F401
from src.services.rotation_manager import RotationManager
from src.services.simulation import DistributionSimulation


class ConsoleMenu:
    """Handles menu navigation, user input validation, and service dispatch."""

    def __init__(
        self,
        rotation_manager: RotationManager,
        simulation: DistributionSimulation,
    ) -> None:
        """Bind rotation manager and simulation service to the console menu."""
        raise NotImplementedError("TODO: Store service references and running flag.")

    def read_choice(self) -> str:
        """Read and strip the user's menu selection from standard input."""
        raise NotImplementedError("TODO: Prompt user and validate non-empty choice.")

    def handle_choice(self, choice: str) -> bool:
        """Dispatch the selected menu option; return False to exit."""
        raise NotImplementedError("TODO: Map menu choices to RotationManager, Simulation, and Scenarios.")

    def run(self) -> None:
        """Run the interactive menu loop until the user chooses to exit."""
        raise NotImplementedError("TODO: Show banner, loop menu display/choice handling until exit.")
