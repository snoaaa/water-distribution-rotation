# Project 3 Specification — Water Distribution Rotation (Village Borehole in Far North)

Reference summary of the teacher's `ALGO MICROPROJECTS` specification so every teammate stays aligned.

---

## 1. Project 3 Requirements

- **Problem:** One borehole, **100 families**, people fight for water.
- **Description:** Circular Queue for water access: each family gets a **20L slot**, then goes to the back of the queue. If a family misses their turn, they go to a **Stack** of missed turns.
- **Mandatory Data Structures:**
  - `Circular Queue` implemented with a **Linked List** (circular `Node` pointers `_front`, `_rear` with `_rear.next -> _front` — **NO modulo library/index trick**; `LinkedList` is also provided separately for singly-linked operations)
  - `Array` for **100 families**
  - `Stack` for **missed turns**
- **Scope:** Simulate **7 days**, **3 turns per day**.
- **System Requirements:**
  - Offline console application.
  - Must handle **water shortage**: if the borehole dries, **pause the queue**.
- **Grading Focus:**
  - Implement circular queue without using the modulo trick — must use pointers.
  - Trace full cycle.

---

## 2. Global Rules (All Projects)

1. **FORBIDDEN built-ins / libraries:**
   - `list.append()`
   - `collections.deque`
   - `queue.Queue`
   - Stack libraries
   - `sort()` / `sorted()` in Python / Java
2. **Must code from scratch:** `Node`, `LinkedList`, `Stack`, `Queue` / `CircularQueue`, and `Array` classes using pointers/references.
3. **Language-Independent Algorithm / Pseudocode + Python (without libraries) + Manual Trace Table** are all mandatory.
4. **Plagiarism threshold:** `< 25%`.

---

## 3. General Guidelines & Customization

Each group work must include:
1. Clear **flowchart**
2. Clear and consistent **algorithm (pseudo-code)**
3. Clean **Python program code**
4. Preference for **user-made functions**
5. Execution with **at least 2 key scenarios** and test cases

- Groups may customize **no more than 20%** of the selected project.
- Group work counts for **25% of the exam**.
- In-person presentation (5–7 minutes max) + neat soft-copy submission of documents and program.

---

## 4. Marks Distribution Sample

| Criterion | Marks |
|-----------|-------|
| Understanding of the work required | 1 mk |
| Flowchart | 2 mks |
| Algorithm (pseudo-code) | 3 mks |
| Python code menus / functionalities | 3 mks |
| Solution analysis / comment and recommendations | 1 mk |
| **Total** | **10 mks** |

---

## 5. Permitted Enhancements (`<= 20%` Customization Boundary)

All structural extras stay faithful to the baseline problem while improving clarity, reliability, and demonstration value:

| Extra / Polish | Purpose | Rule Check |
|----------------|---------|------------|
| Optional `quarter` field on `Family` | Identifies village zones in reports/offline CSV | Optional metadata (`<= 20%`) |
| `TurnRecord` & `SimulationSummary` | Clean tracing for 7-day x 3-turn output & manual trace comparison | Plain domain records |
| `tools/check_constraints.py` + `unittest` | Prevents forbidden imports, `.append()`, `sort()`, and `%` modulo tricks | Dev tooling only (zero impact on pure `src/`) |
| Optional tkinter window (`python main.py --gui`) | Draws the live CircularQueue line (`front`/`rear`/`rear.next`), a board with every family's litres, the missed-turn Stack and an animated 7-day run for the demo | Standard-library only; same services as the console menu, which stays the default (`<= 20%`) |
| Draw.io + Mermaid diagrams | Clean ISO flowcharts and pointer-state visuals for report & slides | Standard academic tooling |
