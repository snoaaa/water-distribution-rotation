# Flowchart Documentation

> **Deliverable Weight:** 2 marks (and Slide 2 of the final presentation).  
> **Primary Tooling:** Create official diagrams with **Draw.io (`diagrams.net`)** and store both the editable `.drawio` source and `.svg`/`.png` exports inside `docs/diagrams/` (see [docs/diagrams/README.md](diagrams/README.md)). Use Mermaid blocks below for fast inline review on GitHub.

---

## 1. Flowchart Checklist

- [ ] Uses standard flowchart symbols (Start/End oval, Process rectangle, Decision diamond, Input/Output parallelogram, Connector arrows)
- [ ] Matches the pseudocode (`docs/02_pseudocode.md`) and Python code (`src/`)
- [ ] Clearly shows pointer-based Circular Queue rotation and Stack push for missed turns
- [ ] Clearly shows the Borehole Dry / Water Shortage pause & resume branch

---

## 2. Diagram Index

| Diagram | Scope | File Path | Status |
|---------|-------|-----------|--------|
| Main Application Flow | Console menu loop & module dispatch | `docs/diagrams/01_main_menu_flow.png` | _Pending_ |
| Turn & Shortage Logic | Serve 20L turn / missed turn Stack / dry pause | `docs/diagrams/02_turn_rotation_flow.png` | _Pending_ |
| 7-Day Simulation Flow | 7 days x 3 turns/day loop | `docs/diagrams/03_simulation_flow.png` | _Pending_ |

---

## 3. Flowchart Draft Workspace (Optional Mermaid Placeholder)

> Replace or update this section once the team designs the official flowcharts.

```mermaid
flowchart TD
    A([Start]) --> B[Initialize 100 Families & Circular Queue]
    B --> C{TODO: Add Menu / Turn / Shortage Branches}
    C --> D([End])
```
