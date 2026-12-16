# Manual Trace Table

> **Mandatory Requirement:** "Every project must be done in Language Independent Algorithm / Pseudocode + One language (Python without libraries) and must include a Manual Trace Table."  
> **Project 3 Grading Focus:** Trace full cycle & pointer movements without modulo arithmetic.

---

## 1. Trace Setup

- **Initial Test Subset (or Full 100-Family Cycle Reference):** _Specify exact initial family list used for hand trace (e.g., F1, F2, F3, ..., F100 or a small trace subset `F1..F4` plus full 100-family cycle summary)._
- **Slot Size:** `20L` per turn
- **Initial Borehole Status:** `ACTIVE`

---

## 2. Full Cycle & Edge-Case Trace Table

Fill in each step manually while walking through the pseudocode line by line:

| Step | Day / Turn | Borehole | Action / Event | `front` Pointer | `rear` Pointer | `rear.next` | Queue Order (`front -> rear`) | Missed `Stack` (`top -> bottom`) | Family Liters / Notes |
|------|------------|----------|----------------|-----------------|----------------|-------------|-------------------------------|----------------------------------|-----------------------|
| 0 | Init | ACTIVE | Load families | `F1` | `F...` | `F1` | `[F1, F2, ...]` | `[]` | Initial circular link established |
| 1 | D1 / T1 | ACTIVE | _TBD_ | _TBD_ | _TBD_ | _TBD_ | _TBD_ | _TBD_ | _TBD_ |
| 2 | D1 / T2 | ACTIVE | _TBD_ | _TBD_ | _TBD_ | _TBD_ | _TBD_ | _TBD_ | _TBD_ |
| 3 | D1 / T3 | _TBD_ | _TBD_ | _TBD_ | _TBD_ | _TBD_ | _TBD_ | _TBD_ | _TBD_ |
| 4 | _TBD_ | DRY | Shortage triggered | _(unchanged)_ | _(unchanged)_ | _(unchanged)_ | _(paused)_ | _(preserved)_ | Queue paused without data loss |
| 5 | _TBD_ | ACTIVE | Water restored | _TBD_ | _TBD_ | _TBD_ | _TBD_ | _TBD_ | Resumes from exact `front` |

---

## 3. Pointer Verification Notes

Document how `front`, `rear`, and `rear.next` behave during:
1. Enqueue into empty vs. non-empty circular queue: _TBD_
2. Normal turn rotation (`rear = front; front = front.next`): _TBD_
3. Missed-turn push onto `Stack`: _TBD_
4. Full-cycle traversal termination condition (`current == front`): _TBD_
