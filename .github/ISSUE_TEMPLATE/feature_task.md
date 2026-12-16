---
name: Feature Task
about: Implement a Project 3 module, data structure, service, or console feature
title: "[Task] "
labels: ["type:implementation"]
---

## Summary

Briefly describe the module or feature being implemented (e.g., pointer-based `CircularQueue`, missed-turn `Stack`, console menu option).

## Related Module / Deliverable

- [ ] `src/structures/` (Node, FixedArray, LinkedList, CircularQueue, Stack)
- [ ] `src/models/` (Family, Borehole, TurnRecord, SimulationSummary)
- [ ] `src/services/` (FamilyRegistry, RotationManager, DistributionSimulation)
- [ ] `src/cli/` (Console menu & display)
- [ ] `src/scenarios/` (Key scenario execution)
- [ ] `tests/` (Unit / scenario tests)

## Acceptance Criteria

- [ ] Method signatures match the module design (or team agreed updates)
- [ ] Uses pure Python without forbidden structures (`list.append`, `collections.deque`, `queue.Queue`, `sort()`, or modulo trick in `CircularQueue`)
- [ ] Corresponding pseudocode / trace table updated in `docs/` if needed
- [ ] Guardrail & unit tests pass (`python tools/check_constraints.py` and `python -m unittest discover -s tests`)
