# Test Scenarios & Test Cases

> **General Guideline #5:** Execution must be demonstrated with **at least 2 key scenarios** and documented test cases.

---

## 1. Key Scenario 1 — Normal 7-Day Rotation Cycle (`scenario_normal_cycle.py`)

- **Objective:** Verify fair 20L water distribution across 100 families over 7 days (3 turns/day = 21 turns) plus missed-turn stacking.
- **Preconditions:**
  - 100 families registered in `FixedArray(100)` and loaded into `CircularQueue`.
  - Borehole status is `ACTIVE`.
  - Missed-turn `Stack` is initially empty.
- **Steps / Inputs:** _TBD (list which turns are served normally vs. which families miss turns)._
- **Expected Outcome:** _TBD (exact served counts, 20L per turn, missed families on Stack, rotated queue order)._
- **Observed Result:** _Pending execution._

---

## 2. Key Scenario 2 — Water Shortage & Queue Pause/Resume (`scenario_water_shortage.py`)

- **Objective:** Verify that when the borehole dries up, the queue pauses without losing queue order or missed-turn history, and resumes seamlessly when water returns.
- **Preconditions:** _TBD_
- **Steps / Inputs:** _TBD_
- **Expected Outcome:** _TBD_
- **Observed Result:** _Pending execution._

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
