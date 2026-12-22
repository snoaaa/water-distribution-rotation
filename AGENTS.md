# AGENTS.md

Instructions for AI coding agents and contributors working in **water-distribution-rotation** (Project 3 — Village Borehole in Far North).

---

## 1. Hard Rules (Never Violate)

These come directly from the course grading rubric and are enforced across `main.py` and `src/` by `tools/check_constraints.py` in CI:

1. **Zero external packages** — Use pure Python standard syntax only (`python >= 3.10`). Do not add `pip` dependencies.
2. **Forbidden built-ins and libraries in `main.py` and `src/`:**
   - NEVER use `list.append()`, `.extend()`, `.insert()`, `.sort()`, `.reverse()`, `sorted()`, or `reversed()`.
   - NEVER import `array`, `bisect`, `collections` (including `collections.abc`), `heapq`, or `queue`.
3. **Pointer-based structures from scratch:**
   - Implement `Node`, `FixedArray`, `LinkedList`, `CircularQueue`, and `Stack` manually in `src/structures/`.
   - `CircularQueue` **MUST** use circular `Node` pointers (`_rear.next -> _front`). **NEVER** use the modulo (`%`) operator for wrap-around indexing.
4. **Module layering (explicit absolute `src.*` imports, strictly downward):**
   - `structures` -> imports only `structures` (never `models`, `services`, `cli`, `scenarios`)
   - `models` -> imports only `models` / `config` (never `services`, `cli`, `scenarios`)
   - `services` -> imports `config`, `structures`, `models`, `services` (never `cli` or `scenarios`)
   - `scenarios` -> imports `config`, `structures`, `models`, `services`, `scenarios` (never `cli`)
   - `cli` -> imports `config`, `structures`, `models`, `services`, `scenarios`, `cli`
   - `gui` -> imports `config`, `structures`, `models`, `services`, `scenarios`, `gui` (optional tkinter window; `cli` and `gui` never import each other)
   - `app.py` / `main.py` -> top-level wiring only.
5. **Customization cap (`<= 20%`):** Keep all enhancements strictly aligned with Project 3 scope (see `docs/00_project_specification.md`).

---

## 2. Human-First Code, Minimal Comments & Performance

Write code that reads like a human teammate wrote it and can be explained easily during an in-person oral defense:

- **Self-explaining code over comments:** Use clear names (`current_family`, `served_liters`, `is_borehole_dry`) and small functions with early returns. If code needs comments to explain what it does, simplify the code.
- **Minimal comments only:**
  - Never add comments that narrate obvious syntax (`# increment size`, `# check if empty`, `# loop over days`), `# type: ignore` clutter, or banner/section dividers (`# === ... ===`, `# --- ... ---`).
  - Add a brief 1-line inline comment **only** for a non-obvious **why**, tuple/data shape, or tricky invariant (e.g., `# Avoid recursing into self.next on circular links`).
- **Minimal docstrings:**
  - Use a short 1-line module docstring and a concise class docstring across `src/`, `tools/`, and `tests/`.
  - Do **not** add docstrings to straightforward methods (`is_empty`, `size`, getters/setters, `__init__`, `__repr__`, simple helpers) or `test_*` methods whose names already describe them.
  - Add a brief 1-line docstring only when a method has a genuinely non-obvious contract or edge case (`rotate_front_to_rear`, `traverse_full_cycle`).
- **Performance & invariants while obeying constraints:**
  - Keep structure and lookup operations $O(1)$ wherever pointers, indices, or ID maps allow (`insert_front`, `insert_rear`, `remove_front`, `enqueue`, `dequeue`, `peek_front`, `peek_rear`, `rotate_front_to_rear`, `push`, `pop`, `peek`, `FixedArray.add/get/set`, `FamilyRegistry.find_family_by_id`).
  - Expose direct $O(1)$ endpoint queries (`peek_rear`, `peek_rear_family`) rather than building full `FixedArray` snapshots when only front/rear or size is needed.
  - Avoid quadratic string `+=` or tuple `(*items, x)` loops; use `str.join(...)` or `tuple(...)` over a local generator for $O(n)$ without `.append()` or `collections`.
  - In optional `src/gui/` code, pre-create and reuse canvas items by ID/cache instead of rebuilding static elements per animation frame, update `Listbox` rows/colors selectively (without `.insert()`), skip redundant no-op tweens, and keep `Node.__repr__` non-recursive so circular pointers never cause `RecursionError`.
  - Return `FixedArray(1)` (with `size() == 0`) from empty snapshot methods (`traverse_full_cycle`, `traverse_top_to_bottom`) because `FixedArray` requires `capacity > 0`.
  - Clear `removed.next = None` when unlinking nodes in `LinkedList`, `CircularQueue`, and `Stack`.
- **Clean defensive boundaries:**
  - Validate invalid inputs (`bool` vs `int`, empty strings, out-of-range IDs) and boundary states explicitly (`IndexError` on out-of-bounds access or empty pop/dequeue/peek, `OverflowError` when `FixedArray` is full, `ValueError`/`TypeError` on bad arguments, safe out-of-bounds pointer/click guards in UI widgets, clean re-prompting on invalid menu choices).

---

## 3. Project Domain Contract

- **100 families** stored in `FixedArray(100)` via `FamilyRegistry`.
- **20L slot** (`WATER_SLOT_LITERS = 20`) dispensed per turn via `Borehole`.
- **Circular rotation:** Served family receives 20L and rotates from front to rear via pointer movement (`CircularQueue.rotate_front_to_rear()`).
- **Missed turns:** Absent family is pushed onto the LIFO `Stack` of missed turns.
- **Water shortage:** When the borehole dries (`Borehole.trigger_shortage()`), the queue **pauses** without modifying queue order or the missed-turn stack, and resumes cleanly from the preserved `_front` pointer once water is restored.
- **Simulation scope:** **7 days**, **3 turns per day** (21 turns total), plus at least **2 executable key scenarios** (`src/scenarios/`).

---

## 4. Docs, Diagrams & Presentation Toolchain

When creating or updating project documentation and visuals, use standard, editable, version-control-friendly tools:

- **Flowcharts & pointer diagrams:** **Draw.io** (`diagrams.net` — commit both editable `.drawio` source and exported `.svg`/`.png` in `docs/diagrams/`) plus **Mermaid** blocks inside Markdown for native GitHub preview.
- **Technical docs & trace tables:** **Markdown** (`docs/*.md`), exported cleanly to PDF when submitting soft copies.
- **Slides:** **PowerPoint** (`presentation/*.pptx`) for the 5–7 minute defense (Items 4 & 5 remain live IDE/program demos).

---

## 5. Workflow & Definition of Done

- Work on a branch off `develop` (`feature/<name>`, `fix/<name>`, or `docs/<name>`). Never commit directly to `main`.
- Repository Admin (`snoaaa`) has `pull_request` bypass enabled on `Protect main and develop` to merge PRs cleanly when needed; teammates still require 1 approving review and passing `verify` and `test` CI checks.
- When implementing any stubbed module:
  1. Replace `NotImplementedError` stubs while preserving public signatures (or update callers + tests together).
  2. Un-skip and complete the matching tests in `tests/test_*.py`.
  3. Keep `docs/02_pseudocode.md` and `docs/03_manual_trace_table.md` aligned with any algorithm changes.
- Before finishing any task, **all three checks must pass**:

```bash
python tools/check_constraints.py
python -m compileall -q main.py src tests tools
python -m unittest discover -s tests -p "test_*.py" -v
```
