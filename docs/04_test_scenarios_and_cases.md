# Test Scenarios & Test Cases

> **General Guideline #5:** Execution must be demonstrated with **at least 2 key scenarios** and documented test cases.

---

## 1. Key Scenario 1 — Normal 7-Day Rotation Cycle (`scenario_normal_cycle.py`)

- **Objective:** Verify fair 20L water distribution across 100 families over 7 days (3 turns/day = 21 turns) plus missed-turn stacking.
- **Preconditions:**
  - 100 families registered in `FixedArray(100)` and loaded into `CircularQueue`.
  - Borehole status is `ACTIVE`.
  - Missed-turn `Stack` is initially empty.
- **Steps / Inputs:**
  1. Run days 1–7, 3 turns per day (21 turns), every family present except:
     - Day 2 turn 2 → `FAM-005` absent
     - Day 4 turn 3 → `FAM-012` absent
     - Day 5 turn 1 → `FAM-013` absent
  2. At the start of day 6, recover the most recent missed family from the `Stack` (re-enqueued at the rear).
  3. Traverse one full queue cycle and check it visits every queued family once.

| Day | Turn 1 | Turn 2 | Turn 3 |
|-----|--------|--------|--------|
| 1 | FAM-001 served | FAM-002 served | FAM-003 served |
| 2 | FAM-004 served | FAM-005 **missed** | FAM-006 served |
| 3 | FAM-007 served | FAM-008 served | FAM-009 served |
| 4 | FAM-010 served | FAM-011 served | FAM-012 **missed** |
| 5 | FAM-013 **missed** | FAM-014 served | FAM-015 served |
| 6 | _FAM-013 recovered to rear_ → FAM-016 served | FAM-017 served | FAM-018 served |
| 7 | FAM-019 served | FAM-020 served | FAM-021 served |

- **Expected Outcome:**
  - 21 turns executed: 18 served × 20L = **360L**, 3 missed, 0 shortage pauses.
  - Missed `Stack` (top → bottom): `FAM-012`, `FAM-005` (size 2, LIFO pop removed `FAM-013`).
  - Queue holds 98 families; next in line is `FAM-022`; full-cycle traversal visits all 98.
- **Observed Result:** `SimulationSummary(days=7, turns=21, liters=360, served=18, missed=3, pauses=0, missed_stack=2)` — matches expected (`tests/test_scenarios.py`).

---

## 2. Key Scenario 2 — Water Shortage & Queue Pause/Resume (`scenario_water_shortage.py`)

- **Objective:** Verify that when the borehole dries up, the queue pauses without losing queue order or missed-turn history, and resumes seamlessly when water returns.
- **Preconditions:**
  - 100 families registered in `FixedArray(100)` and loaded into `CircularQueue`.
  - Borehole status is `ACTIVE`; missed-turn `Stack` is empty.
- **Steps / Inputs:**
  1. Days 1–3: serve normally, except `FAM-006` misses day 2 turn 3 (pushed onto the `Stack`).
  2. Start of day 4: `handle_water_shortage()` → borehole `DRY`.
  3. Day 4 turns 1–3: attempt service while dry; after each attempt check the front (`FAM-010`), the rear (`FAM-009`) and the missed stack size (1) are unchanged.
  4. Start of day 5: `resume_after_shortage()` → borehole `ACTIVE`.
  5. Days 5–7: serve normally; the first served family must be `FAM-010`.

| Day | Turn 1 | Turn 2 | Turn 3 |
|-----|--------|--------|--------|
| 1 | FAM-001 served | FAM-002 served | FAM-003 served |
| 2 | FAM-004 served | FAM-005 served | FAM-006 **missed** |
| 3 | FAM-007 served | FAM-008 served | FAM-009 served |
| 4 | _paused (FAM-010 waiting)_ | _paused_ | _paused_ |
| 5 | FAM-010 served | FAM-011 served | FAM-012 served |
| 6 | FAM-013 served | FAM-014 served | FAM-015 served |
| 7 | FAM-016 served | FAM-017 served | FAM-018 served |

- **Expected Outcome:**
  - 21 turns executed: 17 served × 20L = **340L**, 1 missed, 3 `PAUSED_SHORTAGE` turns.
  - Queue front/rear and missed `Stack` untouched during the dry day; rotation resumes exactly at `FAM-010`.
  - Queue holds 99 families (`FAM-019` next in line) and missed `Stack` still holds `FAM-006` at the end (size 1).
- **Observed Result:** `SimulationSummary(days=7, turns=21, liters=340, served=17, missed=1, pauses=3, missed_stack=1)` — matches expected; the scenario raises `RuntimeError` if any pause or resume check fails (`tests/test_scenarios.py`).

---

## 3. Unit & Edge-Case Test Matrix

Verified with `python tools/check_constraints.py`, `python -m compileall -q main.py src tests tools`, and `python -m unittest discover -s tests -p "test_*.py" -v` (**104 / 104 tests passing**, `0` constraint violations):

| Test ID | Module | Test Case Description | Input / Condition | Expected Output | Observed Status |
|---------|--------|-----------------------|-------------------|-----------------|-----------------|
| TC-01 | `FixedArray` | Reject insertion past capacity `100` | Add 101st family (`FAM-101`) | Raises `OverflowError` (`size` stays `100`) | **PASSED** (`test_array.py`, `test_family_registry.py`) |
| TC-02 | `CircularQueue` | Maintain circular link (`_rear.next is _front`) | Enqueue 1..N families / dequeue to empty | `_rear.next` points to `_front`; empty resets both to `None` | **PASSED** (`test_circular_queue.py`) |
| TC-03 | `CircularQueue` | $O(1)$ pointer rotation without modulo | `rotate_front_to_rear()` on 1-node and 3-node queues | Old `_front` becomes `_rear`, `_front.next` becomes `_front` | **PASSED** (`test_circular_queue.py`) |
| TC-04 | `CircularQueue` | Full-cycle traversal terminates on pointer match | `traverse_full_cycle()` after rotations | Returns `FixedArray` of all N items once (`current is _front`) | **PASSED** (`test_circular_queue.py`) |
| TC-05 | `Stack` | LIFO order & empty-stack guards | Push `FAM-001..FAM-003`, pop all, pop empty | Pops `FAM-003`, `FAM-002`, `FAM-001`; raises `IndexError` on empty | **PASSED** (`test_stack.py`) |
| TC-06 | `RotationManager` | Pause during borehole `DRY` state | `handle_water_shortage()`, attempt serve & miss | Returns `PAUSED_SHORTAGE`, `0L`, `_front`/`_rear`/`Stack` unchanged | **PASSED** (`test_rotation_manager.py`) |
| TC-07 | `RotationManager` | Missed-turn push & LIFO recovery at rear | Mark 2 absent, then `recover_last_missed_family()` | Latest missed family popped and enqueued at `_rear` | **PASSED** (`test_rotation_manager.py`) |
| TC-08 | `FamilyRegistry` | $O(1)$ ID lookup, duplicate check & `bool` guard | Lookup `FAM-042`, duplicate ID, `find_family_by_id(True)` | Returns matching `Family`, rejects duplicate with `ValueError`, returns `None` for `bool` | **PASSED** (`test_family_registry.py`) |
| TC-09 | `DistributionSimulation` | Enforce 7x3 turn cap & exact summary tally | Run full week (`21` turns), try 22nd turn | Summary totals match log; 22nd turn raises `OverflowError` | **PASSED** (`test_simulation.py`) |
| TC-10 | `LinkedList` & `Node` | Unlink middle/head/tail safely & cycle-safe `repr` | Remove head, middle, tail; cyclic `Node.next` | Pointers/tails consistent; `Node.__repr__` avoids `RecursionError` | **PASSED** (`test_linked_list.py`) |
| TC-11 | `ConsoleMenu` & `app` | Input validation, EOF/Ctrl+C exit & options `0`–`9` | Blank/bad choices, options `1`–`9`, `EOFError`, `KeyboardInterrupt` | Clean reprompts, no crashes, all options dispatch properly | **PASSED** (`test_menu.py`) |
| TC-12 | `RotationWindow` (`--gui`) | Live buttons, shortage latch, 21-turn run & empty trace guard | Empty-queue `trace_cycle()`, out-of-bounds click, 21 turns | Empty trace warns cleanly, bad click ignored, 21 turns hit `420 L` | **PASSED** (`test_gui.py`) |
| TC-13 | `check_constraints.py` | Enforce Global Rules & downward layering | AST scan of `main.py`, `src/`, plus negative test fixtures | Flags `.append`/imports/`%`/upward imports; `0` violations in repo | **PASSED** (`test_constraints.py`) |
