# Language-Independent Algorithm & Pseudocode

> **Deliverable Weight:** 3 marks.  
> Every algorithm below is written in language-independent pseudocode and maps 1-to-1 onto the Python modules in `src/` and the flowcharts in [01_flowchart.md](01_flowchart.md).

---

## 0. Notation

| Symbol | Meaning |
|--------|---------|
| `<-` | Assignment |
| `RECORD ... END RECORD` | Structure definition (fields only) |
| `POINTER TO T` | Reference to a value of type `T`, or `NULL` |
| `ALGORITHM Name(params) ... END` | Named procedure; `RETURN` ends it early |
| `IF / THEN / ELSE IF / ELSE / END IF` | Decision |
| `WHILE ... DO ... END WHILE`, `FOR i <- a TO b DO ... END FOR` | Loops (bounds inclusive) |
| `REPEAT ... UNTIL condition` | Loop that runs at least once |
| `CASE x OF ... END CASE`, `x IN {...}` | Multi-way choice / membership test |
| `RAISE ErrorName("...")` | Stop and report an error to the caller |
| `=` / `!=` | Comparison (for pointers: *same node* / *different node*) |
| `X.field` | Field access on the record that pointer `X` refers to |

Constants (from `src/config.py`):

```text
CONSTANT TOTAL_FAMILIES     <- 100
CONSTANT WATER_SLOT_LITERS  <- 20
CONSTANT SIMULATION_DAYS    <- 7
CONSTANT TURNS_PER_DAY      <- 3
```

---

## 1. Data Structure Definitions (Pointer-Based)

### 1.1 `Node` — `src/structures/node.py`

```text
RECORD Node
    data : Family
    next : POINTER TO Node        // NULL when there is no next node
END RECORD

ALGORITHM NewNode(data, nextNode = NULL)
BEGIN
    node      <- allocate Node
    node.data <- data
    node.next <- nextNode
    RETURN node
END
```

### 1.2 `FixedArray` (Capacity = 100) — `src/structures/array.py`

```text
RECORD FixedArray
    slots    : ARRAY[0 .. capacity - 1] OF Family
    size     : INTEGER            // number of slots in use, always 0 <= size <= capacity
    capacity : INTEGER
END RECORD

ALGORITHM NewFixedArray(capacity)
BEGIN
    IF capacity <= 0 THEN
        RAISE ValueError("capacity must be greater than zero")
    END IF
    array.slots    <- ARRAY[0 .. capacity - 1] filled with NULL
    array.size     <- 0
    array.capacity <- capacity
    RETURN array
END

ALGORITHM Add(array, item)                      // O(1)
BEGIN
    IF array.size >= array.capacity THEN
        RAISE OverflowError("FixedArray is full")
    END IF
    array.slots[array.size] <- item
    array.size <- array.size + 1
END

ALGORITHM Get(array, index)                     // O(1)
BEGIN
    IF index < 0 OR index >= array.size THEN
        RAISE IndexError("index out of bounds")
    END IF
    RETURN array.slots[index]
END

ALGORITHM Set(array, index, item)               // O(1)
BEGIN
    IF index < 0 OR index >= array.size THEN
        RAISE IndexError("index out of bounds")
    END IF
    array.slots[index] <- item
END

ALGORITHM IndexOf(array, target)                // O(n) linear search
BEGIN
    FOR index <- 0 TO array.size - 1 DO
        IF array.slots[index] = target THEN
            RETURN index
        END IF
    END FOR
    RETURN -1
END
```

### 1.3 `CircularQueue` (Linked Nodes — NO Modulo) — `src/structures/circular_queue.py`

Invariant: whenever the queue is not empty, `rear.next = front` (the last node points back to the first).

```text
RECORD CircularQueue
    front : POINTER TO Node       // next family to be served
    rear  : POINTER TO Node       // last family in line; rear.next = front
    size  : INTEGER
END RECORD

ALGORITHM IsEmpty(queue)
BEGIN
    RETURN queue.front = NULL
END

ALGORITHM Enqueue(queue, family)                // O(1)
BEGIN
    newNode <- NewNode(family)
    IF queue.front = NULL THEN
        newNode.next <- newNode   // a single node closes the cycle on itself
        queue.front  <- newNode
        queue.rear   <- newNode
    ELSE
        newNode.next    <- queue.front
        queue.rear.next <- newNode
        queue.rear      <- newNode
    END IF
    queue.size <- queue.size + 1
END

ALGORITHM Dequeue(queue)                        // O(1)
BEGIN
    IF queue.front = NULL THEN
        RAISE IndexError("cannot dequeue from an empty CircularQueue")
    END IF
    removed <- queue.front
    IF queue.front = queue.rear THEN            // only one node left
        queue.front <- NULL
        queue.rear  <- NULL
    ELSE
        queue.front     <- removed.next
        queue.rear.next <- queue.front          // keep the cycle closed
    END IF
    removed.next <- NULL
    queue.size   <- queue.size - 1
    RETURN removed.data
END

ALGORITHM PeekFront(queue)                      // O(1)
BEGIN
    IF queue.front = NULL THEN
        RAISE IndexError("cannot peek into an empty CircularQueue")
    END IF
    RETURN queue.front.data
END

ALGORITHM PeekRear(queue)                       // O(1)
BEGIN
    IF queue.rear = NULL THEN
        RAISE IndexError("cannot peek into an empty CircularQueue")
    END IF
    RETURN queue.rear.data
END

ALGORITHM RotateFrontToRear(queue)              // O(1), no node is created or freed
BEGIN
    IF queue.front = NULL THEN
        RAISE IndexError("cannot rotate an empty CircularQueue")
    END IF
    served      <- queue.front
    queue.rear  <- queue.front                  // served family becomes the last in line
    queue.front <- queue.front.next             // its successor is now first
    RETURN served.data
END

ALGORITHM TraverseFullCycle(queue)              // O(n), non-destructive snapshot
BEGIN
    IF queue.front = NULL THEN
        RETURN NewFixedArray(1)                 // empty snapshot (size 0)
    END IF
    snapshot <- NewFixedArray(queue.size)
    Add(snapshot, queue.front.data)
    current <- queue.front.next
    WHILE current != queue.front DO             // pointer equality ends the cycle, no modulo
        Add(snapshot, current.data)
        current <- current.next
    END WHILE
    RETURN snapshot
END
```

### 1.4 `Stack` (Missed Turns — LIFO) — `src/structures/stack.py`

```text
RECORD Stack
    top  : POINTER TO Node        // most recently missed family
    size : INTEGER
END RECORD

ALGORITHM IsEmpty(stack)
BEGIN
    RETURN stack.top = NULL
END

ALGORITHM Push(stack, family)                   // O(1)
BEGIN
    stack.top  <- NewNode(family, stack.top)
    stack.size <- stack.size + 1
END

ALGORITHM Pop(stack)                            // O(1)
BEGIN
    IF stack.top = NULL THEN
        RAISE IndexError("cannot pop from an empty Stack")
    END IF
    removed      <- stack.top
    stack.top    <- removed.next
    removed.next <- NULL
    stack.size   <- stack.size - 1
    RETURN removed.data
END

ALGORITHM Peek(stack)                           // O(1)
BEGIN
    IF stack.top = NULL THEN
        RAISE IndexError("cannot peek into an empty Stack")
    END IF
    RETURN stack.top.data
END

ALGORITHM TraverseTopToBottom(stack)            // O(n), non-destructive snapshot
BEGIN
    IF stack.top = NULL THEN
        RETURN NewFixedArray(1)
    END IF
    snapshot <- NewFixedArray(stack.size)
    current  <- stack.top
    WHILE current != NULL DO
        Add(snapshot, current.data)
        current <- current.next
    END WHILE
    RETURN snapshot
END
```

### 1.5 Domain Records — `src/models/`

```text
RECORD Family
    familyId            : TEXT        // "FAM-001" .. "FAM-100"
    headName            : TEXT
    totalLitersReceived : INTEGER
    turnsServed         : INTEGER
    turnsMissed         : INTEGER
    status              : TEXT        // WAITING | SERVED | MISSED
END RECORD

RECORD Borehole
    name   : TEXT
    state  : TEXT                     // ACTIVE | DRY
    paused : BOOLEAN
END RECORD

RECORD TurnRecord
    day, turnNumber : INTEGER         // day 0 = manual turn from the console menu
    familyId        : TEXT or NULL
    outcome         : TEXT            // SERVED | MISSED | PAUSED_SHORTAGE | RECOVERED | EMPTY_QUEUE
    litersDispensed : INTEGER
    boreholeState   : TEXT
    note            : TEXT
END RECORD

ALGORITHM IsActive(borehole)
BEGIN
    RETURN borehole.state = ACTIVE AND borehole.paused = FALSE
END

ALGORITHM DispenseSlot(borehole, liters)
BEGIN
    IF liters <= 0 THEN
        RAISE ValueError("liters must be greater than zero")
    END IF
    IF NOT IsActive(borehole) THEN
        RETURN 0
    END IF
    RETURN liters
END
```

---

## 2. Core Project Algorithms

The rotation state lives in one `RotationManager` (`src/services/rotation_manager.py`):
`registry : FixedArray(100)`, `borehole : Borehole`, `queue : CircularQueue`, `missedStack : Stack`.

### 2.1 Initialize Village Families & Rotation Queue

`FamilyRegistry.initialize_default_families()` + `RotationManager.load_families_into_queue()`

```text
ALGORITHM InitializeDistribution()
BEGIN
    registry    <- NewFixedArray(TOTAL_FAMILIES)
    borehole    <- Borehole(state <- ACTIVE, paused <- FALSE)
    queue       <- CircularQueue(front <- NULL, rear <- NULL, size <- 0)
    missedStack <- Stack(top <- NULL, size <- 0)

    FOR number <- 1 TO TOTAL_FAMILIES DO
        familyId <- "FAM-" + number written with 3 digits      // FAM-001 .. FAM-100
        IF a family with familyId is already in registry THEN
            RAISE ValueError("duplicate family id")
        END IF
        Add(registry, Family(familyId, status <- WAITING, liters <- 0))
    END FOR

    IF NOT IsEmpty(queue) THEN
        RAISE ValueError("families are already loaded")
    END IF
    FOR index <- 0 TO registry.size - 1 DO
        Enqueue(queue, Get(registry, index))                    // registry order = rotation order
    END FOR
    // Now front = FAM-001, rear = FAM-100, rear.next = front
    RETURN (registry, borehole, queue, missedStack)
END
```

### 2.2 Serve One Turn (20L Slot / Missed Turn / Water Shortage Pause)

`RotationManager.serve_next_turn(family_present, day, turn_number)`

```text
ALGORITHM ServeNextTurn(borehole, queue, missedStack, familyPresent, day, turnNumber)
BEGIN
    IF IsEmpty(queue) THEN
        RETURN TurnRecord(day, turnNumber, NULL, EMPTY_QUEUE, 0, borehole.state)
    END IF

    frontFamily <- PeekFront(queue)

    IF NOT IsActive(borehole) THEN
        // Shortage: front, rear and missedStack stay exactly as they are
        RETURN TurnRecord(day, turnNumber, frontFamily.familyId, PAUSED_SHORTAGE, 0, borehole.state)
    END IF

    IF familyPresent THEN
        liters <- DispenseSlot(borehole, WATER_SLOT_LITERS)
        frontFamily.totalLitersReceived <- frontFamily.totalLitersReceived + liters
        frontFamily.turnsServed         <- frontFamily.turnsServed + 1
        frontFamily.status              <- SERVED
        RotateFrontToRear(queue)                                // rear <- front; front <- front.next
        RETURN TurnRecord(day, turnNumber, frontFamily.familyId, SERVED, liters, borehole.state)
    ELSE
        Dequeue(queue)                                          // leave the active rotation
        frontFamily.turnsMissed <- frontFamily.turnsMissed + 1
        frontFamily.status      <- MISSED
        Push(missedStack, frontFamily)
        RETURN TurnRecord(day, turnNumber, frontFamily.familyId, MISSED, 0, borehole.state)
    END IF
END
```

### 2.3 Handle Borehole Drying & Recovery

`RotationManager.handle_water_shortage()` / `resume_after_shortage()` → `Borehole.trigger_shortage()` / `restore_water()`

```text
ALGORITHM HandleWaterShortage(borehole)
BEGIN
    borehole.state  <- DRY
    borehole.paused <- TRUE
    // queue.front, queue.rear and missedStack.top are deliberately NOT touched
END

ALGORITHM ResumeAfterShortage(borehole)
BEGIN
    borehole.state  <- ACTIVE
    borehole.paused <- FALSE
    // The next ServeNextTurn starts from the preserved queue.front
END
```

### 2.4 Recover the Last Missed Family

`RotationManager.recover_last_missed_family(day, turn_number)`

```text
ALGORITHM RecoverLastMissedFamily(queue, missedStack, day, turnNumber)
BEGIN
    IF IsEmpty(missedStack) THEN
        RAISE IndexError("no missed families to recover")
    END IF
    family <- Pop(missedStack)                                  // most recent absence first (LIFO)
    Enqueue(queue, family)                                      // rejoins at the rear, nobody is overtaken
    RETURN TurnRecord(day, turnNumber, family.familyId, RECOVERED, 0, borehole.state)
END
```

### 2.5 7-Day Simulation (3 Turns Per Day)

`DistributionSimulation.run_full_simulation()` + `build_summary_report()`

```text
ALGORITHM RunSevenDaySimulation(days = SIMULATION_DAYS, turnsPerDay = TURNS_PER_DAY)
BEGIN
    turnLog <- NewFixedArray(days * turnsPerDay)                // 21 records

    FOR day <- 1 TO days DO
        FOR turn <- 1 TO turnsPerDay DO
            IF turnLog.size >= turnLog.capacity THEN
                RAISE OverflowError("all scheduled turns already executed")
            END IF
            record <- ServeNextTurn(borehole, queue, missedStack, TRUE, day, turn)
            Add(turnLog, record)
        END FOR
    END FOR

    RETURN BuildSummaryReport(turnLog, missedStack)
END

ALGORITHM BuildSummaryReport(turnLog, missedStack)
BEGIN
    lastDay <- 0; totalLiters <- 0; served <- 0; missed <- 0; pauses <- 0
    FOR index <- 0 TO turnLog.size - 1 DO
        record <- Get(turnLog, index)
        IF record.day > lastDay THEN
            lastDay <- record.day
        END IF
        totalLiters <- totalLiters + record.litersDispensed
        IF record.outcome = SERVED THEN
            served <- served + 1
        ELSE IF record.outcome = MISSED THEN
            missed <- missed + 1
        ELSE IF record.outcome = PAUSED_SHORTAGE THEN
            pauses <- pauses + 1
        END IF
    END FOR
    OUTPUT lastDay, turnLog.size, served, missed, pauses, totalLiters, missedStack.size
END
```

With every family present and the borehole active, the report is: 7 days, 21 turns, 21 served, 0 missed, 0 pauses, **420 L**, and families `FAM-001 .. FAM-021` served in order.

### 2.6 Offline Console Menu Loop

`ConsoleMenu.run()` / `read_choice()` / `handle_choice()` in `src/cli/menu.py`

```text
ALGORITHM RunConsoleMenu()
BEGIN
    OUTPUT banner
    running <- TRUE
    WHILE running DO
        OUTPUT main menu (options 0 .. 9)
        REPEAT
            INPUT choice                                        // end of input counts as "0"
            choice <- choice without surrounding spaces
        UNTIL choice is not empty

        IF choice = "0" THEN
            OUTPUT "Goodbye"
            running <- FALSE
        ELSE IF choice is not one of "1" .. "9" THEN
            OUTPUT "Invalid option, enter 0 - 9"
        ELSE IF choice IN {"2", "3", "4", "6", "7"} AND registry.size = 0 THEN
            OUTPUT "Choose option 1 first"
        ELSE
            CASE choice OF
                "1": IF registry.size = 0 THEN InitializeDistribution() END IF
                     OUTPUT family table
                "2": OUTPUT ServeNextTurn(..., familyPresent <- TRUE, 0, nextManualTurn)
                "3": OUTPUT ServeNextTurn(..., familyPresent <- FALSE, 0, nextManualTurn)
                "4": IF IsEmpty(missedStack) THEN OUTPUT "Stack is empty"
                     ELSE OUTPUT RecoverLastMissedFamily(...) END IF
                "5": IF IsActive(borehole) THEN HandleWaterShortage(borehole)
                     ELSE ResumeAfterShortage(borehole) END IF
                     OUTPUT borehole status
                "6": OUTPUT TraverseFullCycle(queue), TraverseTopToBottom(missedStack)
                "7": OUTPUT RunSevenDaySimulation()                 // continues the live rotation
                "8": OUTPUT RunScenarioNormalCycle()
                "9": OUTPUT RunScenarioWaterShortage()
            END CASE
            // Any IndexError / OverflowError / ValueError is reported and the loop continues
        END IF
    END WHILE
END
```

---

## 3. Key Scenarios — `src/scenarios/`

```text
ALGORITHM RunScenarioNormalCycle()                // Scenario 1
BEGIN
    InitializeDistribution()
    FOR day <- 1 TO 7 DO
        IF day = 6 THEN
            RecoverLastMissedFamily(queue, missedStack, day, 0)
        END IF
        FOR turn <- 1 TO 3 DO
            present <- NOT ((day = 2 AND turn = 2) OR (day = 4 AND turn = 3) OR (day = 5 AND turn = 1))
            log ServeNextTurn(borehole, queue, missedStack, present, day, turn)
        END FOR
    END FOR
    IF TraverseFullCycle(queue).size != queue.size THEN
        RAISE RuntimeError("cycle traversal disagrees with queue size")
    END IF
    RETURN BuildSummaryReport(...)                // 21 turns, 18 served, 3 missed, 360 L, stack size 2
END

ALGORITHM RunScenarioWaterShortage()              // Scenario 2
BEGIN
    InitializeDistribution()
    FOR day <- 1 TO 3 DO
        FOR turn <- 1 TO 3 DO
            log ServeNextTurn(borehole, queue, missedStack, NOT (day = 2 AND turn = 3), day, turn)
        END FOR
    END FOR

    pausedFamily <- PeekFront(queue); rearBefore <- queue.rear; stackBefore <- missedStack.size
    HandleWaterShortage(borehole)
    FOR turn <- 1 TO 3 DO                         // all of day 4 is dry
        record <- ServeNextTurn(borehole, queue, missedStack, TRUE, 4, turn)
        IF record.outcome != PAUSED_SHORTAGE OR queue.front.data != pausedFamily
           OR queue.rear != rearBefore OR missedStack.size != stackBefore THEN
            RAISE RuntimeError("shortage changed the rotation")
        END IF
    END FOR

    ResumeAfterShortage(borehole)
    first <- ServeNextTurn(borehole, queue, missedStack, TRUE, 5, 1)
    IF first.outcome != SERVED OR first.familyId != pausedFamily.familyId THEN
        RAISE RuntimeError("rotation did not resume from the paused family")
    END IF
    serve the remaining turns of days 5 .. 7 with every family present
    RETURN BuildSummaryReport(...)                // 21 turns, 17 served, 1 missed, 3 pauses, 340 L, stack size 1
END
```
