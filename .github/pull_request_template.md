## What Changed

Briefly explain what this Pull Request adds, fixes, or updates.

Closes #

## Type of Change

- [ ] Data structure implementation (`src/structures/`)
- [ ] Domain model / service (`src/models/`, `src/services/`)
- [ ] Console UI / scenario (`src/cli/`, `src/scenarios/`)
- [ ] Tests (`tests/`)
- [ ] Documentation / Flowchart / Pseudocode / Trace Table (`docs/`, `presentation/`)

## Teacher Spec & Global Rules Check

- [ ] **No forbidden built-ins/libraries** used (`list.append`, `collections.deque`, `queue.Queue`, stack libs, `sort()`, external packages)
- [ ] **Circular Queue uses pointers only** (no modulo `%` array-index trick)
- [ ] **User-made functions & modular structure** respected
- [ ] **No copied code** (original group implementation, plagiarism check < 25%)
- [ ] **Human, clear code & concise comments** (self-explanatory naming, short why-comments only, no bloated/redundant narration)

## Verification

- [ ] `python tools/check_constraints.py` passes
- [ ] `python -m compileall -q main.py src tests tools` passes
- [ ] `python -m unittest discover -s tests -p "test_*.py" -v` passes
- [ ] Tested manually with console scenarios if UI/simulation changed
