"""Static AST checker enforcing the course Global Rules across `main.py` and `src/`.

Verifies that application code does not use:
- Forbidden imports (`array`, `bisect`, `collections`, `heapq`, `queue`)
- Forbidden list/sorting operations (`.append`, `.extend`, `.insert`, `.reverse`, `.sort`, `sorted`, `reversed`)
- Modulo (`%` / `%=`) arithmetic inside `src/structures/circular_queue.py`
- Relative imports inside `src/` or upward layer imports that break modular architecture
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
MAIN_FILE = ROOT_DIR / "main.py"

FORBIDDEN_IMPORTS = {"array", "bisect", "collections", "heapq", "queue"}
FORBIDDEN_ATTR_CALLS = {"append", "extend", "insert", "reverse", "sort"}
FORBIDDEN_BUILTINS = {"reversed", "sorted"}

ALLOWED_LAYER_IMPORTS: dict[str, set[str]] = {
    "structures": {"structures"},
    "models": {"models", "config"},
    "services": {"services", "models", "structures", "config"},
    "scenarios": {"scenarios", "services", "models", "structures", "config"},
    "cli": {"cli", "scenarios", "services", "models", "structures", "config"},
    "gui": {"gui", "scenarios", "services", "models", "structures", "config"},
}


def _top_layer(rel_posix: str) -> str | None:
    """Return the package layer name under `src/`, or None for root modules."""
    if not rel_posix.startswith("src/"):
        return None
    parts = rel_posix.split("/")
    if len(parts) >= 3:
        return parts[1]
    return None


def _check_imports(node: ast.AST, rel_posix: str, layer: str | None) -> list[str]:
    """Check a single import AST node for forbidden modules, relative imports, and layer violations."""
    violations: list[str] = []
    if isinstance(node, ast.ImportFrom) and node.level > 0 and rel_posix.startswith("src/"):
        violations.append(
            f"{rel_posix}:{node.lineno}: relative imports are disallowed in src/; use explicit 'src.*'"
        )

    if isinstance(node, ast.Import):
        names = [alias.name for alias in node.names]
    elif isinstance(node, ast.ImportFrom) and node.module:
        names = [node.module]
    else:
        return violations

    for mod_name in names:
        top_mod = mod_name.split(".")[0]
        if top_mod in FORBIDDEN_IMPORTS:
            violations.append(
                f"{rel_posix}:{node.lineno}: forbidden import '{mod_name}'"
            )
        if layer and mod_name.startswith("src."):
            target_parts = mod_name.split(".")
            if len(target_parts) >= 2:
                target_layer = target_parts[1]
                allowed = ALLOWED_LAYER_IMPORTS.get(layer)
                if (
                    allowed is not None
                    and target_layer in ALLOWED_LAYER_IMPORTS
                    and target_layer not in allowed
                ):
                    violations.append(
                        f"{rel_posix}:{node.lineno}: layer '{layer}' must not import from '{target_layer}'"
                    )
    return violations


def check_source(source: str, rel_posix: str) -> list[str]:
    """Parse Python source text for `rel_posix` (repo-relative POSIX path) and return violations."""
    layer = _top_layer(rel_posix)
    tree = ast.parse(source, filename=rel_posix)

    violations: list[str] = []
    is_circular_queue = rel_posix == "src/structures/circular_queue.py"

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            violations.extend(_check_imports(node, rel_posix, layer))
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute) and node.func.attr in FORBIDDEN_ATTR_CALLS:
                violations.append(
                    f"{rel_posix}:{node.lineno}: forbidden method '.{node.func.attr}()'"
                )
            elif isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_BUILTINS:
                violations.append(
                    f"{rel_posix}:{node.lineno}: forbidden built-in '{node.func.id}()'"
                )
        elif is_circular_queue and isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
            violations.append(
                f"{rel_posix}:{node.lineno}: modulo '%' operator forbidden in CircularQueue"
            )
        elif is_circular_queue and isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Mod):
            violations.append(
                f"{rel_posix}:{node.lineno}: modulo '%=' operator forbidden in CircularQueue"
            )

    return violations


def check_file(file_path: Path) -> list[str]:
    """Read and check a single Python file relative to the repository root."""
    rel_posix = file_path.relative_to(ROOT_DIR).as_posix()
    source = file_path.read_text(encoding="utf-8")
    return check_source(source, rel_posix)


def run_all_checks() -> list[str]:
    """Run constraint checks across `main.py` and all Python files in `src/`."""
    all_violations: list[str] = []
    if MAIN_FILE.exists():
        all_violations.extend(check_file(MAIN_FILE))
    for py_file in sorted(SRC_DIR.rglob("*.py")):
        all_violations.extend(check_file(py_file))
    return all_violations


def main() -> int:
    """CLI entry point returning 0 when compliant, 1 if violations exist."""
    violations = run_all_checks()
    if violations:
        print("Constraint check FAILED:")
        for item in violations:
            print(f"  - {item}")
        return 1
    print("Constraint check PASSED: main.py and all files in src/ comply with project rules.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
