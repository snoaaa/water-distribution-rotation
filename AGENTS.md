# AGENTS.md

Instructions for AI coding agents and contributors working in **water-distribution-rotation** (Project 3 — Village Borehole in Far North).

---

## 1. Hard Rules (Never Violate)

These come directly from the course grading rubric and are enforced across `main.py` and `src/` by `tools/check_constraints.py` in CI:

1. **Zero external packages** — Use pure Python standard syntax only (`python >= 3.10`). Do not add `pip` dependencies.
2. **Forbidden built-ins and libraries in `main.py` and `src/`:**
   - NEVER use `list.append()`, `.extend()`, `.insert()`, `.sort()`, `.reverse()`, `sorted()`, or `reversed()`.
   - NEVER import `array`, `bisect`, `collections` (e.g., `deque`), `heapq`, or `queue` (e.g., `Queue`).
3. **Pointer-based structures from scratch:**
   - Implement `Node`, `FixedArray`, `LinkedList`, `CircularQueue`, and `Stack` manually in `src/structures/`.
   - `CircularQueue` **MUST** use circular `Node` pointers (`_rear.next -> _front`). **NEVER** use the modulo (`%`) operator for wrap-around indexing.
4. **Module layering (explicit absolute `src.*` imports, strictly downward):**
   - `structures` -> imports only `structures` (never `models`, `services`, `cli`, `scenarios`)
   - `models` -> imports only `models` / `config` (never `services`, `cli`, `scenarios`)
   - `services` -> imports `config`, `structures`, `models`, `services` (never `cli` or `scenarios`)
   - `scenarios` -> imports `config`, `structures`, `models`, `services`, `scenarios` (never `cli`)
   - `cli` -> imports `config`, `structures`, `models`, `services`, `scenarios`, `cli`
   - `app.py` / `main.py` -> top-level wiring only.
5. **Customization cap (`<= 20%`):** Keep all enhancements strictly aligned with Project 3 scope (see `docs/00_project_specification.md`).

---

## 2. Human-First Code & Comment Style

Write code that reads naturally to human teammates and can be explained comfortably during an in-person oral defense:

- **Self-explaining code over comments:** Prefer clear, domain-specific names (`current_family`, `served_liters`, `is_borehole_dry`) and small, shallow functions with early returns. If code needs a paragraph to explain what it does, simplify the code instead.
- **Keep comments short and human:**
  - Never write bloated comments, ASCII art banners, or line-by-line narration of obvious syntax (avoid `# increment size by 1`, `# check if empty`, `# loop over days`).
  - Only add brief 1-line inline comments for a non-obvious **why** or tricky pointer invariant (e.g., `# Keep _front intact so rotation resumes here after shortage`).
- **Keep docstrings crisp:**
  - Use a concise 1-line docstring for straightforward methods (`"""Return True when the queue has no nodes."""`).
  - Reserve short multi-line docstrings for class overviews or methods with non-obvious edge cases or contracts.
- **Clean defensive boundaries ("pro & reliable"):**
  - Validate invalid inputs and boundary states explicitly (`IndexError` on out-of-bounds array access or empty queue/stack pop, `OverflowError` when `FixedArray(100)` is full, clean re-prompting on invalid menu choices) rather than failing silently.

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
