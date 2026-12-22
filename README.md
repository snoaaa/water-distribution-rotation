# Water Distribution Rotation — Village Borehole in Far North

**Course:** Algorithms & Data Structures (`ALGO MICROPROJECTS`)  
**Project:** #3 — Water Distribution Rotation (Village Borehole in Far North)  
**Language:** Pure Python (no external or standard data-structure libraries)

---

## 1. Problem Overview

A village in the Far North relies on **one borehole** shared among **100 families**. Without a fair, transparent schedule, conflicts break out at the water point.

This project models and simulates a fair offline rotation system where:

- Each family receives a **20-liter (20L)** slot when at the front of the queue, then rotates to the back of the **Circular Queue**.
- If a family misses their turn, they are pushed onto a **Stack** of missed turns.
- If the borehole dries up (water shortage), the distribution queue **pauses cleanly** without losing queue order or missed-turn state, and resumes once water is available.
- The system simulates **7 days** with **3 turns per day** (21 turns total) and provides an interactive offline console menu plus full cycle tracing.

---

## 2. Mandatory Constraints (Teacher's Global Rules)

Every contributor **must** respect these rules across the entire `src/` package:

1. **No forbidden built-ins or libraries:**
   - Do **NOT** use `list.append()`, `collections.deque`, `queue.Queue`, stack libraries, `sort()`, `sorted()`, or third-party packages.
   - Code `Node`, `FixedArray`, `LinkedList`, `CircularQueue`, and `Stack` **from scratch using pointers/references**.
2. **Pointer-based Circular Queue (no modulo trick):**
   - `CircularQueue` must be implemented on top of linked `Node` pointers (`rear.next -> front`), **never** using `% capacity` index wrap-around.
3. **Clean, modular, user-made functions:**
   - Keep structures, domain models, business logic, console menus, and test scenarios separated into their dedicated modules.
4. **Original work:**
   - Plagiarism check threshold is `< 25%`. Write clean, original team code and matching pseudocode.

---

## 3. Team Members

> Team members have not been added yet. Update this table once everyone joins the GitHub repository.

| # | Full Name | Matricule / ID | GitHub Handle | Assigned Focus |
|---|-----------|----------------|---------------|----------------|
| 1 | _TBD_ | _TBD_ | `@...` | _TBD_ |
| 2 | _TBD_ | _TBD_ | `@...` | _TBD_ |
| 3 | _TBD_ | _TBD_ | `@...` | _TBD_ |
| 4 | _TBD_ | _TBD_ | `@...` | _TBD_ |

---

## 4. Repository Structure

```text
water-distribution-rotation/
├── main.py                              # Console application entry point
├── pyproject.toml                       # Project metadata (Python >=3.10, zero deps)
├── AGENTS.md                            # Rules & module contracts for AI agents
├── README.md                            # Project overview & setup guide
├── CONTRIBUTING.md                      # Branching, PR workflow & coding rules
├── .github/
│   ├── workflows/ci.yml                 # GitHub Actions syntax, rule-guard & test CI
│   ├── ISSUE_TEMPLATE/                  # GitHub feature, bug, deliverable templates
│   └── pull_request_template.md         # GitHub default PR checklist
├── data/
│   └── README.md                        # Offline 100-family dataset format notes
├── docs/
│   ├── 00_project_specification.md      # Full spec, rules & grading rubric
│   ├── 01_flowchart.md                  # Flowchart guide & diagram embeds
│   ├── 02_pseudocode.md                 # Language-independent pseudocode template
│   ├── 03_manual_trace_table.md         # Full-cycle manual trace table template
│   ├── 04_test_scenarios_and_cases.md   # Key scenarios (>=2) & test case matrix
│   ├── 05_analysis_and_report.md        # Analysis, limitations & recommendations
│   ├── 06_presentation_outline.md       # 5-7 min slide deck outline (9 items)
│   └── diagrams/                        # Draw.io sources & .svg/.png exports
│       └── README.md                    # Flowchart symbol & export conventions
├── presentation/                        # Final PowerPoint presentation (.pptx)
├── tools/
│   └── check_constraints.py             # AST checker enforcing course Global Rules
├── src/
│   ├── app.py                           # Application wiring & startup
│   ├── config.py                        # Spec constants (100 families, 20L, 7d x 3t)
│   ├── structures/                      # Custom pointer-based data structures
│   │   ├── node.py                      # Singly-linked Node
│   │   ├── array.py                     # FixedArray (capacity 100, no .append)
│   │   ├── linked_list.py               # Singly LinkedList
│   │   ├── circular_queue.py            # Pointer-based CircularQueue
│   │   └── stack.py                     # Pointer-based LIFO Stack
│   ├── models/                          # Domain entities & trace records
│   │   ├── family.py                    # Family entity & turn counters
│   │   ├── borehole.py                  # Borehole status & pause state
│   │   └── records.py                   # TurnRecord & SimulationSummary contracts
│   ├── services/                        # Core rotation & simulation services
│   │   ├── family_registry.py           # 100-family FixedArray management
│   │   ├── rotation_manager.py          # Rotation, missed turns & shortage pause
│   │   └── simulation.py                # 7-day x 3-turns/day simulation runner
│   ├── cli/                             # Offline console UI
│   │   ├── display.py                   # Formatted tables & status views
│   │   └── menu.py                      # Interactive console menu
│   ├── gui/                             # Optional offline desktop window (stdlib tkinter)
│   │   ├── animation.py                 # Easing curves & clock-based tween runner
│   │   ├── layout.py                    # Queue-line & family-board geometry
│   │   ├── widgets.py                   # Canvas push buttons & speed picker
│   │   └── window.py                    # Queue line, 100-family board (litres), Stack, logs
│   └── scenarios/                       # Mandatory demonstration scenarios
│       ├── scenario_normal_cycle.py     # Scenario 1: Normal 7-day cycle
│       └── scenario_water_shortage.py   # Scenario 2: Borehole dry/pause & resume
└── tests/                               # Standard library unittest suites
    ├── test_constraints.py              # Verifies Global Rule AST compliance
    ├── test_array.py
    ├── test_linked_list.py
    ├── test_circular_queue.py
    ├── test_stack.py
    ├── test_models.py
    ├── test_rotation_manager.py
    ├── test_scenarios.py
    ├── test_menu.py                     # Console menu input & dispatch
    └── test_gui.py                      # GUI layout, launch flag & window actions
```

### Architecture Layering

Dependencies flow strictly downward (enforced by `tools/check_constraints.py`):

```mermaid
flowchart LR
    MAIN["main.py / app.py"] --> CLI["src/cli"]
    MAIN --> GUI["src/gui"]
    GUI --> SCEN
    GUI --> SERV
    CLI --> SCEN["src/scenarios"]
    CLI --> SERV["src/services"]
    SCEN --> SERV
    SCEN --> MOD["src/models"]
    SCEN --> STR["src/structures"]
    SERV --> MOD
    SERV --> STR
```

---

## 5. Git Workflow

- `main` — Protected, stable branch ready for grading and live presentation.
- `develop` — Active integration branch where completed tasks are merged first.
- `feature/<topic>` — Feature branches created off `develop` (e.g., `feature/circular-queue`).
- `docs/<topic>` — Documentation branches created off `develop` (e.g., `docs/manual-trace-table`).
- `fix/<topic>` — Bug-fix branches created off `develop`.

See [CONTRIBUTING.md](CONTRIBUTING.md) for step-by-step Git commands, task splitting suggestions, and code review rules.

---

## 6. Running Locally

Requires **Python 3.10+** (standard library only, no `pip install` needed).

```bash
# Verify syntax and course Global Rules (no list.append, deque, sort, or modulo)
python -m compileall -q main.py src tests tools
python tools/check_constraints.py

# Run the test suite
python -m unittest discover -s tests -p "test_*.py" -v

# Run the offline console menu (default)
python main.py

# Or open the offline desktop window (same features, drawn live)
python main.py --gui
```

The window shows the CircularQueue as an animated line (`front` cards, `...`, `rear`, and the `rear.next` link), a 10 x 10 board with the litres each family has received, the missed-turn Stack, a turn log and a Families table. Keys `1`-`9` press the matching buttons. The GUI uses **tkinter**, which ships with the standard Python installer, so it still needs no `pip install`. The console menu never imports it and remains the primary interface required by the specification.

> Using an AI coding assistant? Point it to [AGENTS.md](AGENTS.md) so it follows all course constraints and keeps code clear with concise, human-style comments.

---

## 7. Academic Deliverables Checklist

- [ ] Custom data structures (`Node`, `FixedArray`, `LinkedList`, `CircularQueue`, `Stack`)
- [ ] Domain models, rotation manager, 7-day simulation & interactive console menu
- [ ] At least 2 executable key scenarios + passing unit tests
- [ ] Clear flowchart via **Draw.io** (`.drawio` + `.svg`/`.png`) & **Mermaid** (`docs/01_flowchart.md` + `docs/diagrams/`)
- [ ] Language-independent pseudocode (`docs/02_pseudocode.md`)
- [ ] Manual Trace Table covering a full rotation cycle (`docs/03_manual_trace_table.md`)
- [ ] Program analysis, limitations, recommendations & references (`docs/05_analysis_and_report.md`)
- [ ] 5–7 minute PowerPoint presentation (`presentation/` + `docs/06_presentation_outline.md`)
