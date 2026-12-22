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
  - Missed `Stack` still holds `FAM-006` at the end (size 1).
- **Observed Result:** `SimulationSummary(days=7, turns=21, liters=340, served=17, missed=1, pauses=3, missed_stack=1)` — matches expected; the scenario raises `RuntimeError` if any pause or resume check fails (`tests/test_scenarios.py`).

---

## 3. Unit & Edge-Case Test Matrix

| Test ID | Module | Test Case Description | Input / Condition | Expected Output | Status |
|---------|--------|-----------------------|-------------------|-----------------|--------|
| TC-01 | `FixedArray` | Reject insertion past capacity 100 | Add 101st family | Raises capacity error | _Pending_ |
| TC-02 | `CircularQueue` | Maintain circular link (`rear.next == front`) | Enqueue N families | `rear.next` points to `front` | _Pending_ |
| TC-03 | `CircularQueue` | Pointer rotation without modulo | Rotate front to rear | Old front becomes rear, `front.next` becomes front | _Pending_ |
| TC-04 | `CircularQueue` | Full-cycle traversal terminates cleanly | Traverse non-empty queue | Visits all N nodes once | _Pending_ |
| TC-05 | `Stack` | LIFO order for missed turns | Push F3 then F7, pop | Pops F7 then F3 | _Pending_ |
| TC-06 | `RotationManager` | Pause during borehole dry state | Trigger shortage, call serve | Queue stays unchanged, returns paused status | _Pending_ |
