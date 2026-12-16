# Contributing Guide

Welcome to the **Water Distribution Rotation** repository! This guide keeps everyone aligned so we can work in parallel without breaking code, losing work, or violating the teacher's rules.

---

## 1. Branching Model

We follow a two-branch workflow (`main` + `develop`):

- **`main`**: Clean, working milestone code only. Never push directly to `main`. Merge from `develop` once a milestone is tested.
- **`develop`**: Our main integration branch. All finished features, tests, and docs merge here via **Pull Requests (PRs)**.
- **Working branches** (always branch off `develop`):
  - `feature/<short-name>` — e.g., `feature/circular-queue`, `feature/console-menu`
  - `docs/<short-name>` — e.g., `docs/pseudocode`, `docs/manual-trace-table`
  - `fix/<short-name>` — e.g., `fix/shortage-pause-state`

### Daily Git Workflow

```bash
# 1. Start from an up-to-date develop branch
git checkout develop
git pull origin develop

# 2. Create your task branch
git checkout -b feature/your-task-name

# 3. Work, test locally, and commit in small logical steps
git add <files-you-changed>
git commit -m "feat(structures): implement pointer-based CircularQueue"

# 4. Push your branch and open a Pull Request into develop on GitHub
git push -u origin feature/your-task-name
```

---

## 2. Suggested Commit Message Format

Keep commit messages short, descriptive, and consistent:

- `feat(<scope>): ...` — New module or behavior (e.g., `feat(stack): implement push and pop with Node`)
- `fix(<scope>): ...` — Bug fix (e.g., `fix(rotation): preserve queue order when borehole pauses`)
- `test(<scope>): ...` — Unit or scenario tests
- `docs(<scope>): ...` — Flowchart, pseudocode, trace table, or README updates
- `refactor(<scope>): ...` — Cleanups without changing behavior

---

## 3. Coding Rules (Strictly Enforced)

Before opening a Pull Request, verify every rule from the course spec:

1. **NO `list.append()`** anywhere in `src/`.
2. **NO `collections.deque`, `queue.Queue`, or stack libraries.**
3. **NO `sort()` or `sorted()`** in Python.
4. **NO modulo `%` wrap-around trick** in `CircularQueue` — traversal and rotation must happen via `Node` pointer manipulation (`rear.next -> front`).
5. **NO external packages** (`pip` libraries) — pure Python standard syntax only.
6. **Human, readable code & concise comments:**
   - Choose clear names (`front_family`, `missed_stack`) so the code reads like plain English.
   - Keep comments short and rare — explain **why** (e.g., pointer ordering or shortage pause invariants), never **what** obvious code already shows.
   - Avoid walls of boilerplate comments or AI-style line-by-line narration; use crisp 1-line docstrings on simple methods.

   ```python
   # Avoid:
   # Increment the size variable by 1 after adding the item to the array
   self._size += 1

   # Prefer (only comment when non-obvious):
   # Re-link rear before moving front so the cycle never breaks mid-turn
   self._rear = self._front
   self._front = self._front.next
   ```
7. **Handle edge cases cleanly:** Raise clear errors on empty pop/dequeue, out-of-bounds index, or full `FixedArray(100)`, and validate console menu inputs cleanly.

---

## 4. How We Can Split Initial Work (Parallel Tracks)

Once team members are added, tasks map cleanly to separate folders to minimize merge conflicts:

- **Track A — Core Linked Structures & Circular Queue:** `node.py`, `linked_list.py`, `circular_queue.py` + corresponding tests.
- **Track B — Fixed Array, Stack & Domain Models:** `array.py`, `stack.py`, `family.py`, `borehole.py`, `records.py` + corresponding tests.
- **Track C — Rotation Services, Simulation & Scenarios:** `family_registry.py`, `rotation_manager.py`, `simulation.py`, `scenarios/` + service tests.
- **Track D — Console Menu & Academic Deliverables:** `cli/` (`menu.py`, `display.py`), `docs/` (flowchart, pseudocode, manual trace table, analysis report), and `presentation/`.

---

## 5. Before Submitting Your Pull Request

Run all three checks locally from the repository root:

```bash
python tools/check_constraints.py
python -m compileall -q main.py src tests tools
python -m unittest discover -s tests -p "test_*.py" -v
```

Fill out the Pull Request template checklist and ask at least one teammate to review before merging into `develop`.

---

## 6. Recommended GitHub Branch Rules (Repo Admin)

Once teammates are added on GitHub (**Settings -> Rules -> Rulesets**):

- Protect **`main`** and **`develop`**: Require a Pull Request before merging, block direct pushes & force pushes, require conversation resolution, and require passing `verify` and `test` CI checks.
- Once all collaborators have joined, set required approving reviews to at least `1`.
