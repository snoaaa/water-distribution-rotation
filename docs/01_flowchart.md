# Flowchart Documentation

> **Deliverable Weight:** 2 marks (and Slide 2 of the final presentation).  
> **Primary Tooling:** Official diagrams are **Draw.io (`diagrams.net`)** files in [`docs/diagrams/`](diagrams/), each committed as an editable `.drawio` source plus `.svg` and `.png` exports (see [docs/diagrams/README.md](diagrams/README.md)). The Mermaid blocks below are lightweight previews of the same flows for quick review on GitHub.

---

## 1. Flowchart Checklist

- [x] Uses standard ISO 5807 symbols: Start/End oval, Process rectangle, Predefined-process rectangle (double sides, links to another flowchart), Decision diamond, Input/Output parallelogram, connector arrows
- [x] Every decision diamond has labelled `Yes` / `No` branches
- [x] Matches the pseudocode ([02_pseudocode.md](02_pseudocode.md)) and the Python code (`src/`)
- [x] Clearly shows pointer-based Circular Queue rotation and Stack push for missed turns
- [x] Clearly shows the Borehole Dry / Water Shortage pause & resume branch

---

## 2. Diagram Index

| # | Diagram | Scope | Pseudocode | Code | Files |
|---|---------|-------|------------|------|-------|
| 1 | Main Menu Flow | Console menu loop & option dispatch (0 - 9) | §2.6 `RunConsoleMenu` | `src/cli/menu.py`, `src/app.py` | [`.drawio`](diagrams/01_main_menu_flow.drawio) · [`.svg`](diagrams/01_main_menu_flow.svg) · [`.png`](diagrams/01_main_menu_flow.png) |
| 2 | Turn & Shortage Logic | Serve 20L turn / missed turn Stack / dry pause | §2.2 `ServeNextTurn` | `RotationManager.serve_next_turn` | [`.drawio`](diagrams/02_turn_rotation_flow.drawio) · [`.svg`](diagrams/02_turn_rotation_flow.svg) · [`.png`](diagrams/02_turn_rotation_flow.png) |
| 3 | 7-Day Simulation Flow | 7 days x 3 turns/day loop and summary report | §2.5 `RunSevenDaySimulation` | `DistributionSimulation.run_full_simulation` | [`.drawio`](diagrams/03_simulation_flow.drawio) · [`.svg`](diagrams/03_simulation_flow.svg) · [`.png`](diagrams/03_simulation_flow.png) |
| 4 | Pointer Structures | `Node`, `CircularQueue` (`front`, `rear`, `rear.next -> front`), `Stack` (`top`) | §1.1, §1.3, §1.4 | `src/structures/` | [`.drawio`](diagrams/04_pointer_structures_diagram.drawio) · [`.svg`](diagrams/04_pointer_structures_diagram.svg) · [`.png`](diagrams/04_pointer_structures_diagram.png) |

---

## 3. Main Menu Flow (`01_main_menu_flow`)

![Main menu flow](diagrams/01_main_menu_flow.svg)

Key points:
- Blank input re-prompts; `0` prints *Goodbye* and ends; anything outside `1 .. 9` prints *not a valid option* and returns to the menu.
- Options `2, 3, 4, 6, 7` need registered families, so before option `1` they print *Choose option 1 first*.
- Errors raised inside an action (`IndexError`, `OverflowError`, `ValueError`, `RuntimeError`) are printed and the loop continues; `Ctrl+C` is caught by `app.main()`.
- `python main.py --gui` opens the optional desktop window instead. Its buttons are numbered `1 .. 9` and call the same actions, so flowcharts 2 and 3 apply unchanged; only the input step (button click instead of typed choice) differs.

```mermaid
flowchart TD
    S([Start: python main.py]) --> W[create_application: FamilyRegistry, Borehole ACTIVE, RotationManager, DistributionSimulation]
    W --> B[/Show banner/]
    B --> M[/Show main menu 0 - 9/]
    M --> R[/Read choice/]
    R --> E{Choice empty?}
    E -- Yes --> R
    E -- No --> Z{Choice = 0?}
    Z -- Yes --> G[/Print Goodbye/] --> X([End])
    Z -- No --> V{Choice in 1 .. 9?}
    V -- No --> I[/Print not a valid option/] --> M
    V -- Yes --> F{Choice in 2,3,4,6,7 AND no families?}
    F -- Yes --> P[/Print Choose option 1 first/] --> M
    F -- No --> A[[Run selected action 1 - 9]]
    A --> M
```

| Option | Action |
|--------|--------|
| 1 | Register 100 families if the registry is empty (FixedArray + Enqueue), then show the family table |
| 2 | `ServeNextTurn(present = TRUE)` — see flowchart 2 |
| 3 | `ServeNextTurn(present = FALSE)` — family pushed onto the missed-turn Stack |
| 4 | If the Stack is empty print a notice, else `RecoverLastMissedFamily` (pop, enqueue at rear) |
| 5 | Borehole ACTIVE ? `HandleWaterShortage` : `ResumeAfterShortage` |
| 6 | `TraverseFullCycle(queue)` + `TraverseTopToBottom(missedStack)` |
| 7 | `RunSevenDaySimulation()` on the live rotation — see flowchart 3 |
| 8 | Key Scenario 1: normal 7-day cycle |
| 9 | Key Scenario 2: water shortage pause & resume |

---

## 4. Turn & Shortage Logic (`02_turn_rotation_flow`)

![Turn rotation flow](diagrams/02_turn_rotation_flow.svg)

```mermaid
flowchart TD
    S([Start: ServeNextTurn familyPresent, day, turn]) --> Q{Queue empty?}
    Q -- Yes --> QE[/Return EMPTY_QUEUE record/] --> X([End])
    Q -- No --> PK[frontFamily <- PeekFront queue]
    PK --> A{Borehole ACTIVE?}
    A -- No --> PA[Shortage pause: do NOT move front, rear or missedStack]
    PA --> PO[/Return PAUSED_SHORTAGE record, 0 L/] --> X
    A -- Yes --> F{Family present?}
    F -- Yes --> SV[liters <- DispenseSlot 20 L; frontFamily +20 L, SERVED]
    SV --> RT[RotateFrontToRear: rear <- front; front <- front.next]
    RT --> SO[/Return SERVED record, 20 L/] --> X
    F -- No --> DQ[Dequeue queue; frontFamily MISSED]
    DQ --> PU[Push missedStack, frontFamily: top <- new Node]
    PU --> MO[/Return MISSED record, 0 L/] --> X
```

---

## 5. 7-Day Simulation Flow (`03_simulation_flow`)

![Simulation flow](diagrams/03_simulation_flow.svg)

```mermaid
flowchart TD
    S([Start: RunSevenDaySimulation days = 7, turnsPerDay = 3]) --> I[turnLog <- FixedArray 21; day <- 1]
    I --> D{day <= days?}
    D -- No --> SR[BuildSummaryReport: add liters, count SERVED / MISSED / PAUSED]
    SR --> O[/Output report/] --> X([End])
    D -- Yes --> T1[turn <- 1]
    T1 --> T{turn <= turnsPerDay?}
    T -- No --> DI[day <- day + 1] --> D
    T -- Yes --> FL{turnLog full?}
    FL -- Yes --> OV[/Raise OverflowError/] --> XE([End - error])
    FL -- No --> SN[[record <- ServeNextTurn TRUE, day, turn]]
    SN --> AD[Add turnLog, record]
    AD --> TI[turn <- turn + 1] --> T
```

---

## 6. Pointer Structures (`04_pointer_structures_diagram`)

![Pointer structures](diagrams/04_pointer_structures_diagram.svg)

```mermaid
flowchart LR
    subgraph CircularQueue["CircularQueue after InitializeDistribution"]
        direction LR
        F1["FAM-001 | next"] --> F2["FAM-002 | next"] --> F3["FAM-003 | next"] --> FD["..."] --> F100["FAM-100 | next"]
        F100 -. "rear.next = front" .-> F1
    end
    front([front]) --> F1
    rear([rear]) --> F100

    subgraph Stack["Missed-turn Stack (LIFO)"]
        direction LR
        S5["FAM-005 | next"] --> S2["FAM-002 | next"] --> NULL["NULL"]
    end
    top([top]) --> S5
```

Pointer rules shown in the diagram:
1. **Enqueue** — `newNode.next <- front; rear.next <- newNode; rear <- newNode` (a single node points to itself).
2. **RotateFrontToRear** — `rear <- front; front <- front.next`; no node is created or freed, so the cycle stays closed in O(1).
3. **TraverseFullCycle** — starts at `front` and stops when `current = front` again (pointer equality, never modulo).
4. **Push / Pop** — `top <- new Node(f, top)` / `removed <- top; top <- removed.next; removed.next <- NULL`.
