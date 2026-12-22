"""Console formatting and display helpers for offline menus and trace output."""

from __future__ import annotations

from src.models.borehole import Borehole
from src.models.family import Family
from src.models.records import SimulationSummary, TurnRecord
from src.services.rotation_manager import RotationManager
from src.structures.array import FixedArray

RULE = "-" * 64
IDS_PER_LINE = 8
FAMILIES_PER_LINE = 4

MENU_OPTIONS = (
    ("1", "Initialize / view 100 registered families"),
    ("2", "Serve next 20L water turn"),
    ("3", "Record missed turn (push to Stack)"),
    ("4", "Recover missed turn (pop from Stack)"),
    ("5", "Toggle borehole shortage (dry/pause vs. active/resume)"),
    ("6", "Trace full CircularQueue cycle & inspect missed-turn Stack"),
    ("7", "Run 7-day x 3-turns/day simulation"),
    ("8", "Run Key Scenario 1 (Normal 7-day cycle)"),
    ("9", "Run Key Scenario 2 (Water shortage pause & resume)"),
    ("0", "Exit"),
)


def _family_ids(snapshot: FixedArray, separator: str) -> str:
    """Join family IDs from a snapshot, wrapping every IDS_PER_LINE entries."""
    lines = (
        separator.join(
            str(snapshot.get(index).family_id)
            for index in range(start, min(start + IDS_PER_LINE, snapshot.size()))
        )
        for start in range(0, snapshot.size(), IDS_PER_LINE)
    )
    return ("\n" + " " * 4).join(lines)


def show_banner() -> None:
    print(RULE)
    print("  VILLAGE BOREHOLE - WATER DISTRIBUTION ROTATION (Far North)")
    print("  100 families | 20L per turn | 7 days x 3 turns per day")
    print(RULE)


def show_main_menu() -> None:
    print()
    print("MAIN MENU")
    for key, label in MENU_OPTIONS:
        print(f"  {key}. {label}")


def display_message(message: str) -> None:
    print(f"  > {message}")


def display_borehole_status(borehole: Borehole) -> None:
    rotation = "PAUSED" if borehole.is_paused() else "RUNNING"
    print(f"Borehole: {borehole.name} | state: {borehole.state} | rotation: {rotation}")


def display_family_table(families: FixedArray) -> None:
    print(f"Registered families: {families.size()}")
    for start in range(0, families.size(), FAMILIES_PER_LINE):
        cells = (
            _family_cell(families.get(index))
            for index in range(start, min(start + FAMILIES_PER_LINE, families.size()))
        )
        print("  " + " | ".join(cells))


def _family_cell(family: Family) -> str:
    return f"{family.family_id} {family.status:<7} {family.total_liters_received:>4}L"


def display_queue_state(manager: RotationManager) -> None:
    snapshot = manager.get_queue_snapshot()
    print(f"CircularQueue (front -> rear), size {manager.queue_size()}:")
    if snapshot.is_empty():
        print("    (empty)")
        return
    front_id = snapshot.get(0).family_id
    rear_id = snapshot.get(snapshot.size() - 1).family_id
    print(f"    {_family_ids(snapshot, ' -> ')}")
    print(f"  front = {front_id} | rear = {rear_id} | rear.next = {front_id} (cycle closed)")


def display_missed_stack(manager: RotationManager) -> None:
    snapshot = manager.get_missed_stack_snapshot()
    print(f"Missed-turn Stack (top -> bottom), size {manager.missed_stack_size()}:")
    if snapshot.is_empty():
        print("    (empty)")
        return
    print(f"    {_family_ids(snapshot, ' | ')}")


def display_turn_record(record: TurnRecord) -> None:
    # Day 0 marks a turn triggered by hand from the menu rather than the 7-day schedule
    if record.day:
        when = f"Day {record.day} Turn {record.turn_number}"
    else:
        when = f"Manual #{record.turn_number}"
    family = record.family_id if record.family_id is not None else "-"
    line = (
        f"  {when:<14} {family!s:<8} {record.outcome:<16} "
        f"{record.liters_dispensed:>3}L  [{record.borehole_state}]"
    )
    if record.note:
        line = f"{line}  {record.note}"
    print(line)


def display_simulation_report(report: SimulationSummary) -> None:
    rows = (
        ("Days simulated", report.days_simulated),
        ("Turns executed", report.turns_executed),
        ("Turns served", report.turns_served),
        ("Turns missed", report.turns_missed),
        ("Shortage pauses", report.shortage_pauses),
        ("Total liters dispensed", f"{report.total_liters_dispensed} L"),
        ("Families left on missed Stack", report.remaining_missed_stack_size),
    )
    print(RULE)
    print("SIMULATION REPORT")
    for label, value in rows:
        print(f"  {label:<30} {value}")
    print(RULE)
