# Language-Independent Algorithm & Pseudocode

> **Deliverable Weight:** 3 marks.  
> Keep all algorithms language-independent (do not reference Python-specific built-ins like `append()` or `deque`).

---

## 1. Data Structure Definitions (Pointer-Based)

### 1.1 `Node`
```text
RECORD Node
    data : Family / Object
    next : Pointer to Node (or NULL)
END RECORD
```

### 1.2 `FixedArray` (Capacity = 100)
```text
// TODO: Define fixed-size array fields (slots[0..99], size, capacity)
// TODO: Write Add, Get, Set, and Find algorithms using manual index bounds
```

### 1.3 `CircularQueue` (Linked List with Pointers — NO Modulo)
```text
// TODO: Define front pointer, rear pointer, size
// TODO: Write Enqueue(family) maintaining rear.next <- front
// TODO: Write Dequeue() handling empty, single-node, and multi-node cases
// TODO: Write RotateFrontToRear() moving rear <- front and front <- front.next
// TODO: Write TraverseFullCycle() stopping when current == front again
```

### 1.4 `Stack` (Missed Turns — LIFO)
```text
// TODO: Define top pointer, size
// TODO: Write Push(family), Pop(), Peek(), IsEmpty()
```

---

## 2. Core Project Algorithms

### 2.1 Initialize Village Families & Rotation Queue
```text
ALGORITHM InitializeDistribution()
BEGIN
    // TODO: Populate FixedArray with 100 families
    // TODO: Enqueue each family into CircularQueue in order
END
```

### 2.2 Serve One Turn (20L Slot / Missed Turn / Water Shortage Pause)
```text
ALGORITHM ServeNextTurn(borehole, queue, missedStack, familyPresent)
BEGIN
    // TODO: If borehole is DRY/PAUSED -> keep queue pointers unchanged and return paused notice
    // TODO: If familyPresent is TRUE -> allocate 20L, update stats, rotate front to rear via pointers
    // TODO: Else -> mark missed, dequeue/remove from active front, push onto missedStack
END
```

### 2.3 Handle Borehole Drying & Recovery
```text
ALGORITHM HandleWaterShortage(borehole)
BEGIN
    // TODO: Mark borehole DRY and pause queue without altering front/rear or missedStack
END

ALGORITHM ResumeAfterShortage(borehole)
BEGIN
    // TODO: Mark borehole ACTIVE and unpause queue
END
```

### 2.4 7-Day Simulation (3 Turns Per Day)
```text
ALGORITHM RunSevenDaySimulation(days = 7, turnsPerDay = 3)
BEGIN
    // TODO: For day <- 1 to days:
    // TODO:     For turn <- 1 to turnsPerDay:
    // TODO:         Execute ServeNextTurn(...) and log step
    // TODO: Output summary report
END
```
