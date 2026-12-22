"""Repository guardrail tests verifying compliance with the course Global Rules."""

from __future__ import annotations

import unittest

from tools.check_constraints import check_source, run_all_checks


class TestGlobalRuleConstraints(unittest.TestCase):
    """Ensures application code obeys forbidden-structure, modulo, and layering rules."""

    def test_repo_complies_with_global_rules(self) -> None:
        """Fail if `main.py` or any module in `src/` violates project constraints."""
        violations = run_all_checks()
        self.assertEqual(violations, [], msg="\n".join(violations))

    def test_checker_flags_forbidden_methods_and_builtins(self) -> None:
        """Verify AST guardrail catches list.append(), sort(), and sorted()."""
        bad_code = "items = []\nitems.append(1)\nitems.sort()\nother = sorted(items)\n"
        violations = check_source(bad_code, "src/services/example.py")
        self.assertEqual(len(violations), 3)

    def test_checker_flags_forbidden_imports(self) -> None:
        """Verify AST guardrail catches collections, queue, array, and bisect imports."""
        bad_code = "from collections import deque\nimport queue\n"
        violations = check_source(bad_code, "src/services/example.py")
        self.assertEqual(len(violations), 2)

    def test_checker_flags_modulo_in_circular_queue(self) -> None:
        """Verify AST guardrail catches % and %= inside circular_queue.py."""
        bad_code = "idx = (0 + 1) % 10\nidx %= 10\n"
        violations = check_source(bad_code, "src/structures/circular_queue.py")
        self.assertEqual(len(violations), 2)

    def test_checker_flags_upward_layer_and_relative_imports(self) -> None:
        """Verify AST guardrail catches upward layer imports and relative imports in src/."""
        bad_code = "from src.services.rotation_manager import RotationManager\nfrom .node import Node\n"
        violations = check_source(bad_code, "src/structures/example.py")
        self.assertEqual(len(violations), 2)

    def test_checker_keeps_gui_and_cli_independent(self) -> None:
        gui_importing_cli = "from src.cli.menu import ConsoleMenu\n"
        services_importing_gui = "from src.gui.window import RotationWindow\n"
        self.assertEqual(len(check_source(gui_importing_cli, "src/gui/example.py")), 1)
        self.assertEqual(len(check_source(services_importing_gui, "src/services/example.py")), 1)
