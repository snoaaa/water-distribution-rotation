"""Interactive offline console menu controller (options 0-9)."""

from __future__ import annotations

from src.cli import display
from src.config import TOTAL_FAMILIES
from src.scenarios import run_scenario_normal_cycle, run_scenario_water_shortage
from src.services.rotation_manager import RotationManager
from src.services.simulation import DistributionSimulation

EXIT_CHOICE = "0"
PROMPT = "\nSelect an option (0-9): "


class ConsoleMenu:
    """Handles menu navigation, user input validation, and service dispatch."""

    def __init__(
        self,
        rotation_manager: RotationManager,
        simulation: DistributionSimulation,
    ) -> None:
        if not isinstance(rotation_manager, RotationManager):
            raise TypeError("rotation_manager must be a RotationManager instance.")
        if not isinstance(simulation, DistributionSimulation):
            raise TypeError("simulation must be a DistributionSimulation instance.")
        self.rotation_manager: RotationManager = rotation_manager
        self.simulation: DistributionSimulation = simulation
        self.running: bool = False
        self._manual_turns: int = 0
        self._actions = {
            "1": self._show_families,
            "2": self._serve_turn,
            "3": self._record_missed_turn,
            "4": self._recover_missed_turn,
            "5": self._toggle_shortage,
            "6": self._trace_cycle,
            "7": self._run_simulation,
            "8": self._run_normal_scenario,
            "9": self._run_shortage_scenario,
        }

    def read_choice(self) -> str:
        """Prompt until a non-empty choice is typed; end of input counts as Exit."""
        while True:
            try:
                choice = input(PROMPT).strip()
            except EOFError:
                return EXIT_CHOICE
            if choice:
                return choice
            display.display_message("Please type a menu number.")

    def handle_choice(self, choice: str) -> bool:
        """Dispatch the selected menu option; return False to exit."""
        if choice == EXIT_CHOICE:
            display.display_message("Goodbye - water rotation closed.")
            return False

        action = self._actions.get(choice)
        if action is None:
            display.display_message(f"'{choice}' is not a valid option. Enter a number from 0 to 9.")
            return True

        try:
            action()
        except (IndexError, OverflowError, ValueError, RuntimeError) as error:
            display.display_message(f"Could not complete that action: {error}")
        return True

    def run(self) -> None:
        display.show_banner()
        self.running = True
        while self.running:
            display.show_main_menu()
            self.running = self.handle_choice(self.read_choice())

    def _families_loaded(self) -> bool:
        if self.rotation_manager.registry.total_registered() > 0:
            return True
        display.display_message("No families registered yet. Choose option 1 first.")
        return False

    def _next_manual_turn(self) -> int:
        self._manual_turns += 1
        return self._manual_turns

    def _show_families(self) -> None:
        registry = self.rotation_manager.registry
        if registry.total_registered() == 0:
            registry.initialize_default_families(TOTAL_FAMILIES)
            self.rotation_manager.load_families_into_queue()
            display.display_message(f"{TOTAL_FAMILIES} families registered and queued for rotation.")
        display.display_family_table(registry.get_all_families())

    def _serve_turn(self) -> None:
        if self._families_loaded():
            self._play_turn(family_present=True)

    def _record_missed_turn(self) -> None:
        if self._families_loaded():
            self._play_turn(family_present=False)

    def _play_turn(self, family_present: bool) -> None:
        record = self.rotation_manager.serve_next_turn(family_present, 0, self._next_manual_turn())
        display.display_turn_record(record)
        next_family = self.rotation_manager.peek_next_family()
        if next_family is not None:
            display.display_message(f"Next in line: {next_family.family_id}")

    def _recover_missed_turn(self) -> None:
        if not self._families_loaded():
            return
        if self.rotation_manager.missed_stack_size() == 0:
            display.display_message("The missed-turn Stack is empty; nobody to recover.")
            return
        record = self.rotation_manager.recover_last_missed_family(0, self._next_manual_turn())
        display.display_turn_record(record)

    def _toggle_shortage(self) -> None:
        borehole = self.rotation_manager.borehole
        if borehole.is_active():
            self.rotation_manager.handle_water_shortage()
            display.display_message("Borehole is DRY. Rotation paused; queue and Stack are preserved.")
        else:
            self.rotation_manager.resume_after_shortage()
            display.display_message("Water restored. Rotation resumes from the same front family.")
        display.display_borehole_status(borehole)

    def _trace_cycle(self) -> None:
        if not self._families_loaded():
            return
        display.display_borehole_status(self.rotation_manager.borehole)
        display.display_queue_state(self.rotation_manager)
        display.display_missed_stack(self.rotation_manager)

    def _run_simulation(self) -> None:
        if not self._families_loaded():
            return
        if self.simulation.get_turn_log().is_full():
            # A finished week cannot log more turns, so the next run continues the rotation as a new week
            self.simulation = DistributionSimulation(
                self.rotation_manager,
                self.simulation.days,
                self.simulation.turns_per_day,
            )
        display.display_borehole_status(self.rotation_manager.borehole)
        summary = self.simulation.run_full_simulation()
        turn_log = self.simulation.get_turn_log()
        for index in range(turn_log.size()):
            display.display_turn_record(turn_log.get(index))
        display.display_simulation_report(summary)

    def _run_normal_scenario(self) -> None:
        display.display_message("Scenario 1: normal 7-day cycle with 3 absences and 1 recovery.")
        display.display_simulation_report(run_scenario_normal_cycle())

    def _run_shortage_scenario(self) -> None:
        display.display_message("Scenario 2: borehole dry on day 4, rotation resumes on day 5.")
        display.display_simulation_report(run_scenario_water_shortage())
