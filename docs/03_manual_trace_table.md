# Manual Trace Table

> **Mandatory Requirement:** "Every project must be done in Language Independent Algorithm / Pseudocode + One language (Python without libraries) and must include a Manual Trace Table."  
> **Project 3 Grading Focus:** Trace a full circular queue cycle & pointer movements without modulo arithmetic.

---

## 1. Trace Setup

- **Hand-Trace Subset (Part A):** Four families `FAM-001` (`N1`), `FAM-002` (`N2`), `FAM-003` (`N3`), `FAM-004` (`N4`) loaded into `FixedArray(4)` and linked in `CircularQueue` (`_rear.next -> _front`). Tracing 4 nodes lets every single pointer transition (`_front`, `_rear`, `_rear.next`), absence push (`Stack`), dry-borehole pause, recovery pop, and complete wrap-around back to `FAM-001` be checked by hand line by line.
- **Full 100-Family Verification (Part B):** All `TOTAL_FAMILIES = 100` households (`FAM-001`..`FAM-100`) verified against the live Python execution (`python main.py` scenarios 1 and 2, `21` scheduled turns across `7` days x `3` turns/day).
- **Water Slot Allocation:** `WATER_SLOT_LITERS = 20L` per turn
- **Initial Borehole Status:** `ACTIVE`

---

## 2. Full Cycle & Edge-Case Trace Table

### Part A — Complete Step-by-Step Hand Trace (`FAM-001` .. `FAM-004`)

Nodes `N1..N4` are allocated once during initialization (`N1 -> N2 -> N3 -> N4 -> N1`). Rotation moves pointers only; `Dequeue` unlinks the front node and resets its `.next` pointer to `NULL`.

| Step | Day / Turn | Borehole | Action / Event | `_front` Pointer | `_rear` Pointer | `_rear.next` | Queue Order (`_front -> _rear`) | Missed `Stack` (`top -> bottom`) | Family Liters & Pointer Notes |
|------|------------|----------|----------------|------------------|-----------------|--------------|---------------------------------|----------------------------------|-------------------------------|
| 0 | Init | `ACTIVE` | Load `FAM-001..FAM-004` | `N1 (FAM-001)` | `N4 (FAM-004)` | `N1 (FAM-001)` | `[FAM-001, FAM-002, FAM-003, FAM-004]` | `[]` (`_top = NULL`) | All `0L`; circular link closed (`N4.next -> N1`) |
| 1 | D1 / T1 | `ACTIVE` | Serve `FAM-001` (+20L) | `N2 (FAM-002)` | `N1 (FAM-001)` | `N2 (FAM-002)` | `[FAM-002, FAM-003, FAM-004, FAM-001]` | `[]` | `FAM-001: 20L`; `_rear <- N1`, `_front <- N1.next` (`N2`) |
| 2 | D1 / T2 | `ACTIVE` | `FAM-002` absent | `N3 (FAM-003)` | `N1 (FAM-001)` | `N3 (FAM-003)` | `[FAM-003, FAM-004, FAM-001]` | `[FAM-002]` | `N2` dequeued (`N2.next <- NULL`); pushed to `Stack` (`0L`) |
| 3 | D1 / T3 | `ACTIVE` | Serve `FAM-003` (+20L) | `N4 (FAM-004)` | `N3 (FAM-003)` | `N4 (FAM-004)` | `[FAM-004, FAM-001, FAM-003]` | `[FAM-002]` | `FAM-003: 20L`; `_rear <- N3`, `_front <- N3.next` (`N4`) |
| 4 | D2 / T1 | `DRY` | `TriggerShortage()` | `N4 (FAM-004)` | `N3 (FAM-003)` | `N4 (FAM-004)` | `[FAM-004, FAM-001, FAM-003]` | `[FAM-002]` | Borehole enters `DRY` (`paused = True`); queue preserved |
| 5 | D2 / T2 | `DRY` | Turn attempted (`PAUSED_SHORTAGE`) | `N4 (FAM-004)` | `N3 (FAM-003)` | `N4 (FAM-004)` | `[FAM-004, FAM-001, FAM-003]` | `[FAM-002]` | `0L` dispensed; `_front`, `_rear`, `Stack` untouched |
| 6 | D2 / T3 | `ACTIVE` | `RestoreWater()` | `N4 (FAM-004)` | `N3 (FAM-003)` | `N4 (FAM-004)` | `[FAM-004, FAM-001, FAM-003]` | `[FAM-002]` | Borehole `ACTIVE`; resumes from preserved `_front` (`FAM-004`) |
| 7 | D3 / T1 | `ACTIVE` | Serve `FAM-004` (+20L) | `N1 (FAM-001)` | `N4 (FAM-004)` | `N1 (FAM-001)` | `[FAM-001, FAM-003, FAM-004]` | `[FAM-002]` | `FAM-004: 20L`; `_front` wraps cleanly back to `FAM-001` |
| 8 | D3 / T2 | `ACTIVE` | Recover last missed (`FAM-002`) | `N1 (FAM-001)` | `N5 (FAM-002)` | `N1 (FAM-001)` | `[FAM-001, FAM-003, FAM-004, FAM-002]` | `[]` (`_top = NULL`) | `Pop(Stack)` removes `FAM-002`; `Enqueue` links `N4.next -> N5 -> N1` |
| 9 | D3 / T3 | `ACTIVE` | Serve `FAM-001` (+20L) | `N3 (FAM-003)` | `N1 (FAM-001)` | `N3 (FAM-003)` | `[FAM-003, FAM-004, FAM-002, FAM-001]` | `[]` | `FAM-001: 40L` (2nd round started) |
| 10 | D4 / T1 | `ACTIVE` | Serve `FAM-003` (+20L) | `N4 (FAM-004)` | `N3 (FAM-003)` | `N4 (FAM-004)` | `[FAM-004, FAM-002, FAM-001, FAM-003]` | `[]` | `FAM-003: 40L` |
| 11 | D4 / T2 | `ACTIVE` | Serve `FAM-004` (+20L) | `N5 (FAM-002)` | `N4 (FAM-004)` | `N5 (FAM-002)` | `[FAM-002, FAM-001, FAM-003, FAM-004]` | `[]` | `FAM-004: 40L` |
| 12 | D4 / T3 | `ACTIVE` | Serve `FAM-002` (+20L) | `N1 (FAM-001)` | `N5 (FAM-002)` | `N1 (FAM-001)` | `[FAM-001, FAM-003, FAM-004, FAM-002]` | `[]` | `FAM-002: 20L`; full cycle wraps cleanly back to `FAM-001` |
| 13 | Trace | `ACTIVE` | `TraverseFullCycle()` | `N1 (FAM-001)` | `N5 (FAM-002)` | `N1 (FAM-001)` | `[FAM-001, FAM-003, FAM-004, FAM-002]` | `[]` | Walks `N1 -> N3 -> N4 -> N5 -> N1`; stops on `current == _front` (`4` nodes) |

#### Single-Node & Empty-Queue Boundary Trace

| Step | Action | `_front` Before | `_rear` Before | `_front` After | `_rear` After | `_rear.next` After | Notes |
|------|--------|-----------------|----------------|----------------|---------------|--------------------|-------|
| B1 | `Enqueue("FAM-001")` on empty | `NULL` | `NULL` | `N1` | `N1` | `N1` | Single node points to itself (`N1.next <- N1`) |
| B2 | `RotateFrontToRear()` on single node | `N1` | `N1` | `N1` | `N1` | `N1` | `_rear <- N1`, `_front <- N1.next` keeps self-loop valid |
| B3 | `Dequeue()` on single node | `N1` | `N1` | `NULL` | `NULL` | `NULL` | `N1.next <- NULL`; queue resets cleanly to empty (`size = 0`) |

---

### Part B — Live 100-Family Reference Check (Scenario 1 & Scenario 2)

Cross-checked directly against `python main.py` (Menu Options `8` and `9`, `FAM-001..FAM-100`):

| Scenario & Checkpoint | Borehole | Action / Event | `_front` | `_rear` | `_rear.next` | Queue Size | Missed `Stack` (`top -> bottom`) | Total Liters Dispensed |
|-----------------------|----------|----------------|----------|---------|--------------|------------|----------------------------------|------------------------|
| **S1** Init | `ACTIVE` | Load 100 families | `FAM-001` | `FAM-100` | `FAM-001` | `100` | `[]` | `0L` |
| **S1** D1 / T1 | `ACTIVE` | Serve `FAM-001` | `FAM-002` | `FAM-001` | `FAM-002` | `100` | `[]` | `20L` |
| **S1** D2 / T2 | `ACTIVE` | `FAM-005` absent | `FAM-006` | `FAM-004` | `FAM-006` | `99` | `[FAM-005]` | `80L` |
| **S1** D4 / T3 | `ACTIVE` | `FAM-012` absent | `FAM-013` | `FAM-011` | `FAM-013` | `98` | `[FAM-012, FAM-005]` | `200L` |
| **S1** D5 / T1 | `ACTIVE` | `FAM-013` absent | `FAM-014` | `FAM-011` | `FAM-014` | `97` | `[FAM-013, FAM-012, FAM-005]` | `200L` |
| **S1** D6 start | `ACTIVE` | Recover last missed (`FAM-013`) | `FAM-016` | `FAM-013` | `FAM-016` | `98` | `[FAM-012, FAM-005]` | `240L` |
| **S1** D7 / T3 | `ACTIVE` | Serve `FAM-021` (week end) | `FAM-022` | `FAM-021` | `FAM-022` | `98` | `[FAM-012, FAM-005]` | `360L` (`18` served, `3` missed) |
| **S2** D2 / T3 | `ACTIVE` | `FAM-006` absent | `FAM-007` | `FAM-005` | `FAM-007` | `99` | `[FAM-006]` | `100L` |
| **S2** D3 / T3 | `ACTIVE` | Serve `FAM-009` before shortage | `FAM-010` | `FAM-009` | `FAM-010` | `99` | `[FAM-006]` | `160L` |
| **S2** D4 / T1–T3 | `DRY` | Borehole dry (`3` paused turns) | `FAM-010` | `FAM-009` | `FAM-010` | `99` | `[FAM-006]` | `160L` (`front`, `rear`, `Stack` frozen) |
| **S2** D5 / T1 | `ACTIVE` | Resume water & serve `FAM-010` | `FAM-011` | `FAM-010` | `FAM-011` | `99` | `[FAM-006]` | `180L` (resumed at exact `front`) |
| **S2** D7 / T3 | `ACTIVE` | Serve `FAM-018` (week end) | `FAM-019` | `FAM-018` | `FAM-019` | `99` | `[FAM-006]` | `340L` (`17` served, `1` missed, `3` pauses) |

---

## 3. Pointer Verification Notes

1. **Enqueue into empty vs. non-empty circular queue (`CircularQueue.enqueue`):**
   - When the queue is empty (`_front is None`), `new_node.next` is set to `new_node` itself and both `_front` and `_rear` point to `new_node`, establishing a valid 1-node cycle (`_rear.next is _front`).
   - When non-empty, `new_node.next` points to `_front`, `_rear.next` updates to `new_node`, and `_rear` moves to `new_node`, keeping the circle closed in $O(1)$ without scanning from `_front`.
2. **Normal turn rotation (`self._rear = self._front; self._front = self._front.next`):**
   - Order matters: updating `_rear` to the old `_front` first preserves the link to the node immediately following the old `_front` (`_front.next`) before advancing `_front`.
   - Because `_rear.next` already pointed to `_front`, setting `_rear = _front` automatically leaves the new `_rear.next` pointing to the new `_front` (`_front.next`), using zero allocations and zero modulo (`%`) arithmetic. When `size == 1`, `_front` and `_rear` both remain on the single self-linked node.
3. **Missed-turn push onto `Stack` & recovery (`dequeue` + `push` / `pop` + `enqueue`):**
   - An absent front family leaves the active queue via `dequeue()`: if `_front is _rear` (1 node left), both pointers become `None`; otherwise `_front` advances to `removed.next` and `_rear.next` is relinked to the new `_front`. Setting `removed.next = None` prevents dangling references into the active queue before pushing the `Family` onto the LIFO `Stack` (`_top`).
   - Recovery pops `_top` in $O(1)$ (`_top = removed.next; removed.next = None`) and re-enqueues the family at `_rear` so no queued family loses its place.
4. **Full-cycle traversal termination condition (`current is self._front`):**
   - `traverse_full_cycle()` checks `_front is None` (returning an empty `FixedArray(1)`), starts `current` at `_front`, records `current.data`, advances `current = current.next`, and stops immediately when `current is self._front`.
   - Because every mutating operation preserves the single closed cycle `_rear.next is _front`, `current` reaches `_front` again after visiting every queued node exactly once ($O(q)$ steps, $q = \text{queue size}$). During a `DRY` shortage, `_front`, `_rear`, and `_rear.next` do not move, so pausing never breaks the cycle invariant.
