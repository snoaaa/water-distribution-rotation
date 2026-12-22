"""Create the M4 defense PowerPoint presentation."""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

PRESENTATION_DIR = r"C:\Users\HP\water-distribution-rotation\presentation"
DIAGRAMS_DIR = r"C:\Users\HP\water-distribution-rotation\docs\diagrams"

# Create presentation with widescreen layout
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Color palette
DARK_BLUE = RGBColor(0x1B, 0x2A, 0x4A)
MEDIUM_BLUE = RGBColor(0x2F, 0x9E, 0x44)
LIGHT_BLUE = RGBColor(0xD6, 0xEC, 0xFD)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK_TEXT = RGBColor(0x1F, 0x29, 0x33)
MEDIUM_TEXT = RGBColor(0x52, 0x60, 0x6D)
ACCENT_ORANGE = RGBColor(0xD6, 0x7B, 0x0F)
GRAY_BG = RGBColor(0xF4, 0xF6, 0xF8)
GRAY_BORDER = RGBColor(0xD3, 0xDA, 0xE1)


def add_background(slide, color=WHITE):
    """Set slide background color."""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_shape(slide, left, top, width, height, fill_color=None, line_color=None, line_width=None, shape_type=None):
    """Add a rectangle shape."""
    if shape_type is None:
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    else:
        shape = slide.shapes.add_shape(shape_type, left, top, width, height)
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        if line_width:
            shape.line.width = line_width
    else:
        shape.line.fill.background()
    return shape


def add_text_box(slide, left, top, width, height, text, font_size=18, font_color=DARK_TEXT, bold=False, alignment=PP_ALIGN.LEFT, font_name="Calibri"):
    """Add a text box with formatted text."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = font_color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox


def add_multi_text_box(slide, left, top, width, height, lines, font_size=16, font_color=DARK_TEXT, bold=False, line_spacing=1.2, alignment=PP_ALIGN.LEFT, font_name="Calibri"):
    """Add a text box with multiple lines of text."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(font_size)
        p.font.color.rgb = font_color
        p.font.bold = bold
        p.font.name = font_name
        p.alignment = alignment
        p.space_after = Pt(font_size * (line_spacing - 1))
    return txBox


def add_accent_line(slide, left, top, width, color=MEDIUM_BLUE, height=Pt(4)):
    """Add a horizontal accent line."""
    return add_shape(slide, left, top, width, height, fill_color=color)


# ============================================================
# SLIDE 1: Topic's need and objectives
# ============================================================
slide1 = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout
add_background(slide1, WHITE)

# Left accent bar
add_shape(slide1, Inches(0.8), Inches(1.5), Pt(4), Inches(5.5), fill_color=DARK_BLUE)

# Title
add_text_box(slide1, Inches(1.2), Inches(1.6), Inches(11), Inches(1.2),
             "Topic's Need and Objectives", font_size=36, font_color=DARK_BLUE, bold=True)

# Subtitle line
add_accent_line(slide1, Inches(1.2), Inches(3.0), Inches(3), MEDIUM_BLUE, Pt(3))

# Context text
context_lines = [
    "A community borehole in the Far North serves 100 village families.",
    "Without a deterministic turn order and clear shortage handling,",
    "disputes break out whenever water pressure drops or households arrive late.",
]
add_multi_text_box(slide1, Inches(1.2), Inches(3.3), Inches(10), Inches(2.2),
                   context_lines, font_size=17, font_color=DARK_TEXT, line_spacing=1.4)

# Objectives box
add_shape(slide1, Inches(1.2), Inches(5.8), Inches(5.5), Inches(1.2), fill_color=LIGHT_BLUE, line_color=MEDIUM_BLUE, line_width=Pt(1))
obj_lines = [
    "Obj. 1: Fair fixed-quota rotation — 20L per turn, pointer-based CircularQueue",
    "Obj. 2: Accountability for missed turns — LIFO Stack for absent families",
    "Obj. 3: Safe shortage pause/resume — freeze rotation state, resume cleanly",
    "Obj. 4: Offline reproducibility — pure Python, 7 days x 3 turns (21 turns)",
]
add_multi_text_box(slide1, Inches(1.4), Inches(5.9), Inches(5.1), Inches(1.0),
                   obj_lines, font_size=12, font_color=DARK_TEXT, line_spacing=1.1)

# Right side: key stats
add_shape(slide1, Inches(7.0), Inches(1.5), Inches(5.8), Inches(5.5), fill_color=GRAY_BG, line_color=GRAY_BORDER, line_width=Pt(1))
add_text_box(slide1, Inches(7.3), Inches(1.7), Inches(5.2), Inches(0.6),
             "Key Metrics", font_size=22, font_color=DARK_BLUE, bold=True)
stats = [
    "100 Families registered",
    "20 L per turn quota",
    "7 Days x 3 Turns = 21 turns",
    "Fixed-point CircularQueue (no modulo)",
    "LIFO Stack for missed turns",
    "Borehole DRY pause/resume invariant",
]
add_multi_text_box(slide1, Inches(7.3), Inches(2.4), Inches(5.2), Inches(3.5),
                   stats, font_size=14, font_color=DARK_TEXT, line_spacing=1.3)

# ============================================================
# SLIDE 2: Presentation of the flowchart
# ============================================================
slide2 = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide2, WHITE)

# Title
add_text_box(slide2, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8),
             "Presentation of the Flowchart", font_size=32, font_color=DARK_BLUE, bold=True)
add_accent_line(slide2, Inches(0.8), Inches(1.15), Inches(3), MEDIUM_BLUE, Pt(3))

# Embed the turn rotation flowchart - use .png
png_path = os.path.join(DIAGRAMS_DIR, "02_turn_rotation_flow.png")
slide2.shapes.add_picture(png_path, Inches(0.5), Inches(1.5), Inches(6.5), Inches(5.2))

# Caption
add_text_box(slide2, Inches(0.5), Inches(6.8), Inches(6.5), Inches(0.4),
             "Fig. 1: ServeNextTurn flow — 20L slot / missed turn / shortage pause", font_size=10, font_color=MEDIUM_TEXT, alignment=PP_ALIGN.CENTER)

# Right side: summary
add_shape(slide2, Inches(7.3), Inches(1.5), Inches(5.5), Inches(5.5), fill_color=GRAY_BG, line_color=GRAY_BORDER, line_width=Pt(1))
add_text_box(slide2, Inches(7.5), Inches(1.7), Inches(5.1), Inches(0.6),
             "Flowchart Highlights", font_size=20, font_color=DARK_BLUE, bold=True)
highlights = [
    "Start → Check queue empty?",
    "  → Yes: Return EMPTY_QUEUE",
    "  → No: Check Borehole ACTIVE?",
    "    → Dry: PAUSED_SHORTAGE (preserve pointers)",
    "    → Active: Family present?",
    "      → Present: Dispense 20L, rotate front→rear",
    "      → Absent: Dequeue, push to missed Stack",
    "End",
]
add_multi_text_box(slide2, Inches(7.5), Inches(2.4), Inches(5.1), Inches(4.5),
                   highlights, font_size=12, font_color=DARK_TEXT, line_spacing=1.2)

# ============================================================
# SLIDE 3: Tools used
# ============================================================
slide3 = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide3, WHITE)

add_text_box(slide3, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8),
             "Tools Used", font_size=32, font_color=DARK_BLUE, bold=True)
add_accent_line(slide3, Inches(0.8), Inches(1.15), Inches(3), MEDIUM_BLUE, Pt(3))

# Tools grid
tools_data = [
    ("Language", "Python 3.10+\nstdlib only, zero pip packages"),
    ("Version Control", "Git & GitHub\nmain + develop branching"),
    ("Flowcharts & Diagrams", "Draw.io (draw.net)\n.svg / .png exports"),
    ("Documentation", "Markdown (.md)\nexportable to PDF"),
    ("Verification", "unittest (104 tests)\ncheck_constraints.py"),
    ("Optional UI", "standard library\ntkinter (--gui flag)"),
]

for i, (tool, desc) in enumerate(tools_data):
    row = i // 3
    col = i % 3
    left = Inches(0.8 + col * 4.2)
    top = Inches(1.5 + row * 2.3)
    
    # Card background
    add_shape(slide3, left, top, Inches(3.9), Inches(2.0), fill_color=GRAY_BG, line_color=GRAY_BORDER, line_width=Pt(1))
    
    # Tool name
    add_text_box(slide3, left + Inches(0.2), top + Inches(0.15), Inches(3.5), Inches(0.6),
                 tool, font_size=15, font_color=DARK_BLUE, bold=True)
    
    # Description
    add_text_box(slide3, left + Inches(0.2), top + Inches(0.75), Inches(3.5), Inches(1.1),
                 desc, font_size=11, font_color=DARK_TEXT)

# ============================================================
# SLIDE 4: Presentation of Python code (Live IDE)
# ============================================================
slide4 = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide4, WHITE)

add_text_box(slide4, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8),
             "Presentation of Python Code — Live IDE Walkthrough", font_size=28, font_color=DARK_BLUE, bold=True)
add_accent_line(slide4, Inches(0.8), Inches(1.15), Inches(3), MEDIUM_BLUE, Pt(3))

# Left: Module diagram
add_shape(slide4, Inches(0.7), Inches(1.4), Inches(5.8), Inches(5.8), fill_color=GRAY_BG, line_color=GRAY_BORDER, line_width=Pt(1))
add_text_box(slide4, Inches(0.9), Inches(1.5), Inches(5.4), Inches(0.5),
             "Module Layering (Downward Only)", font_size=17, font_color=DARK_BLUE, bold=True)

# Import chain - simplified as text labels
modules = [
    ("cli/menu.py", "ConsoleMenu"),
    ("cli/display.py", "display"),
    ("app.py", "run_console / run_gui"),
    ("main.py", "Entry point"),
    ("services/rotation_manager.py", "RotationManager"),
    ("services/simulation.py", "DistributionSimulation"),
    ("services/family_registry.py", "FamilyRegistry"),
    ("models/borehole.py", "Borehole"),
    ("models/family.py", "Family"),
    ("models/records.py", "TurnRecord / SimSummary"),
    ("structures/circular_queue.py", "CircularQueue"),
    ("structures/stack.py", "Stack"),
    ("structures/array.py", "FixedArray"),
    ("structures/node.py", "Node"),
    ("config.py", "Constants"),
]

for i, (module, cls) in enumerate(modules):
    top = Inches(2.1 + (i % 5) * 1.1)
    left = Inches(1.0 + (i % 5) * 1.15)
    add_shape(slide4, left, top, Inches(1.0), Inches(0.9), fill_color=DARK_BLUE, line_color=WHITE, line_width=Pt(1))
    add_text_box(slide4, left + Inches(0.05), top + Inches(0.1), Inches(0.9), Inches(0.7),
                 f"{module}\n{cls}", font_size=8, font_color=WHITE, bold=False, alignment=PP_ALIGN.CENTER)

# Right: Pointer structure focus
add_shape(slide4, Inches(6.8), Inches(1.4), Inches(6.0), Inches(5.8), fill_color=GRAY_BG, line_color=GRAY_BORDER, line_width=Pt(1))
add_text_box(slide4, Inches(7.0), Inches(1.5), Inches(5.6), Inches(0.5),
             "Pointer Structures — O(1) Operations", font_size=16, font_color=DARK_BLUE, bold=True)

pointer_ops = [
    "CircularQueue.rotate_front_to_rear():",
    "  _rear = _front;  _front = _front.next",
    "  — No modulo, no node allocation, true O(1)",
    "",
    "CircularQueue.enqueue(data):",
    "  new_node.next = _front;  _rear.next = new_node;  _rear = new_node",
    "  — Rear-pointer insertion, O(1)",
    "",
    "Stack.push(data):",
    "  self._top = Node(data, self._top)",
    "  — LIFO pointer chain, O(1)",
    "",
    "Stack.pop():",
    "  removed = self._top;  self._top = removed.next;  removed.next = None",
    "  — Unlink removed.next = None (invariant)",
    "",
    "FixedArray.add/get/set:index: O(1) direct access;",
    "  scan index_of: O(n) linear scan",
    "",
    "No .append(), .sort(), .reverse() — implemented",
    "from scratch with fixed slots [None]*capacity",
]
add_multi_text_box(slide4, Inches(7.0), Inches(2.1), Inches(5.6), Inches(4.8),
                   pointer_ops, font_size=11, font_color=DARK_TEXT, line_spacing=1.15)

# ============================================================
# SLIDE 5: Live Program — Key Scenarios 1 & 2
# ============================================================
slide5 = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide5, WHITE)

add_text_box(slide5, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8),
             "Live Program — Key Scenarios 1 & 2", font_size=30, font_color=DARK_BLUE, bold=True)
add_accent_line(slide5, Inches(0.8), Inches(1.15), Inches(3), MEDIUM_BLUE, Pt(3))

# Scenario 1 - Normal cycle
add_shape(slide5, Inches(0.7), Inches(1.4), Inches(5.8), Inches(3.0), fill_color=LIGHT_BLUE, line_color=MEDIUM_BLUE, line_width=Pt(1))
add_text_box(slide5, Inches(0.9), Inches(1.5), Inches(5.4), Inches(0.5),
             "Scenario 1: Normal 7-Day Cycle", font_size=18, font_color=DARK_BLUE, bold=True)
s1_lines = [
    "• 7 days × 3 turns/day = 21 turns total",
    "• 18 families served × 20L = 360 L dispensed",
    "• 3 families absent → pushed onto LIFO Stack",
    "• 1 recovery: pop Stack, re-enqueue at rear",
    "• Final: missed_stack_size = 2 (last missed not recovered)",
]
add_multi_text_box(slide5, Inches(0.9), Inches(2.1), Inches(5.4), Inches(2.2),
                   s1_lines, font_size=13, font_color=DARK_TEXT, line_spacing=1.2)

# Run scenario live
add_text_box(slide5, Inches(0.9), Inches(4.6), Inches(5.4), Inches(0.5),
             "Live: python main.py → Option 9", font_size=15, font_color=DARK_BLUE, bold=True)

# Scenario 2 - Water shortage
add_shape(slide5, Inches(6.8), Inches(1.4), Inches(5.8), Inches(3.0), fill_color=RGBColor(0xFF, 0xF0, 0xE0), line_color=ACCENT_ORANGE, line_width=Pt(1))
add_text_box(slide5, Inches(7.0), Inches(1.5), Inches(5.4), Inches(0.5),
             "Scenario 2: Water Shortage", font_size=18, font_color=DARK_BLUE, bold=True)
s2_lines = [
    "• Borehole turns DRY on Day 4",
    "• Rotation pauses: queue order preserved",
    "• _front, _rear, _rear.next, Stack all intact",
    "• Water restored Day 5: resume from same front family",
    "• 17 served × 20L = 340 L dispensed (1 pause)",
    "• Final: missed_stack_size = 1 (only 1 absence)",
]
add_multi_text_box(slide5, Inches(7.0), Inches(2.1), Inches(5.4), Inches(2.2),
                   s2_lines, font_size=13, font_color=DARK_TEXT, line_spacing=1.2)

add_text_box(slide5, Inches(7.0), Inches(4.6), Inches(5.4), Inches(0.5),
             "Live: python main.py → Option 9", font_size=15, font_color=DARK_BLUE, bold=True)

# Demo command line at bottom
add_text_box(slide5, Inches(0.7), Inches(6.5), Inches(11), Inches(0.5),
             "Run: python main.py          |          GUI: python main.py --gui  |  Scenario 1: Menu Option 9  |  Scenario 2: Menu Option 9", 
             font_size=11, font_color=MEDIUM_TEXT, alignment=PP_ALIGN.CENTER)

# ============================================================
# SLIDE 6: Analysis / comment of the program
# ============================================================
slide6 = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide6, WHITE)

add_text_box(slide6, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8),
             "Analysis / Comment of the Program", font_size=30, font_color=DARK_BLUE, bold=True)
add_accent_line(slide6, Inches(0.8), Inches(1.15), Inches(3), MEDIUM_BLUE, Pt(3))

# Big-O table
add_shape(slide6, Inches(0.7), Inches(1.4), Inches(7.5), Inches(5.3), fill_color=GRAY_BG, line_color=GRAY_BORDER, line_width=Pt(1))
add_text_box(slide6, Inches(0.9), Inches(1.5), Inches(7.1), Inches(0.5),
             "Big-O Complexity Summary", font_size=18, font_color=DARK_BLUE, bold=True)

# Table header
header_x = Inches(1.0)
col_widths = [Inches(2.5), Inches(2.0), Inches(1.5), Inches(1.5)]
headers = ["Operation", "Structure / Service", "Time", "Space"]
y_header = Inches(2.1)
for i, (h, w) in enumerate(zip(headers, col_widths)):
    x_pos = header_x + sum([cw for cw in col_widths[:i]]) if i > 0 else header_x
    add_shape(slide6, x_pos, y_header, w, Inches(0.4),
              fill_color=DARK_BLUE, line_color=WHITE, line_width=Pt(1))
    add_text_box(slide6, x_pos, y_header + Inches(0.1), w, Inches(0.3),
                 h, font_size=11, font_color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

# Table rows
rows = [
    ("register_family / find_family_by_id", "FamilyRegistry (FixedArray + ID index)", "O(1)", "O(N)"),
    ("FixedArray get / set / index_of", "FixedArray", "O(1) / O(n)", "O(N)"),
    ("rotate_front_to_rear", "CircularQueue", "O(1)", "O(1) aux"),
    ("enqueue / dequeue / peek", "CircularQueue", "O(1)", "O(1) aux"),
    ("push / pop / peek", "Stack", "O(1)", "O(1) aux"),
    ("traverse_full_cycle", "CircularQueue", "O(q)", "O(q) snapshot"),
    ("run_full_simulation", "DistributionSimulation", "O(D·T) = O(21)", "O(D·T) = O(21)"),
]

y_row = Inches(2.6)
for j, (op, struct, time, space) in enumerate(rows):
    bg_color = GRAY_BG if j % 2 == 0 else WHITE
    add_shape(slide6, header_x, y_row, Inches(7.5), Inches(0.38), fill_color=bg_color, line_color=GRAY_BORDER, line_width=Pt(0.5))
    add_text_box(slide6, header_x + Inches(0.1), y_row + Inches(0.04), col_widths[0], Inches(0.32),
                 op, font_size=10, font_color=DARK_TEXT)
    add_text_box(slide6, header_x + col_widths[0] + Inches(0.1), y_row + Inches(0.04), col_widths[1], Inches(0.32),
                 struct, font_size=10, font_color=DARK_TEXT)
    add_text_box(slide6, header_x + col_widths[0] + col_widths[1] + Inches(0.1), y_row + Inches(0.04), col_widths[2], Inches(0.32),
                 time, font_size=10, font_color=MEDIUM_BLUE)
    add_text_box(slide6, header_x + col_widths[0] + col_widths[1] + col_widths[2] + Inches(0.1), y_row + Inches(0.04), col_widths[3], Inches(0.32),
                 space, font_size=10, font_color=MEDIUM_BLUE)
    y_row += Inches(0.38)

# Right side: technical evaluation
add_shape(slide6, Inches(8.5), Inches(1.4), Inches(4.5), Inches(5.3), fill_color=GRAY_BG, line_color=GRAY_BORDER, line_width=Pt(1))
add_text_box(slide6, Inches(8.7), Inches(1.5), Inches(4.1), Inches(0.5),
             "Technical Evaluation", font_size=17, font_color=DARK_BLUE, bold=True)
eval_lines = [
    "• Pointer-linked CircularQueue beats array",
    "  shifting: O(1) relink vs O(q) shift per turn",
    "",
    "• Shortage safety by invariant:",
    "  paused=True short-circuits serve_next_turn",
    "  → zero drift in turn order during dry periods",
    "",
    "• Endpoint queries over snapshots:",
    "  O(1) peek_rear()/peek_rear_family() avoids",
    "  full FixedArray allocation every frame",
    "",
    "• Stack LIFO recovery: pop returns most recent",
    "  missed family first; older entries wait",
]
add_multi_text_box(slide6, Inches(8.7), Inches(2.1), Inches(4.1), Inches(4.5),
                   eval_lines, font_size=10, font_color=DARK_TEXT, line_spacing=1.2)

# ============================================================
# SLIDE 7: Limitations of the solution
# ============================================================
slide7 = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide7, WHITE)

add_text_box(slide7, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8),
             "Limitations of the Solution", font_size=30, font_color=DARK_BLUE, bold=True)
add_accent_line(slide7, Inches(0.8), Inches(1.15), Inches(3), ACCENT_ORANGE, Pt(3))

add_shape(slide7, Inches(0.7), Inches(1.4), Inches(11.8), Inches(5.8), fill_color=GRAY_BG, line_color=GRAY_BORDER, line_width=Pt(1))

limitations = [
    ("No persistent storage across restarts:",
     "All registered families, cumulative liter totals, queue order, and stack entries remain in memory only; restarting the program resets state to 0."),
    ("Flat 20L quota per household:",
     "Every family receives the exact same 20L slot per turn regardless of household size (children or elders)."),
    ("Fixed LIFO recovery policy:",
     "recover_last_missed_family() recovers only the single most recent missed household (_top) and sends it to the rear of the queue; older absences deeper in the Stack wait until newer entries are popped."),
    ("Manual shortage toggle:",
     "Borehole ACTIVE/DRY transitions are triggered manually from the menu or simulation script rather than from automated flow-rate or water-level hardware telemetry."),
    ("Fixed single-borehole capacity:",
     "FamilyRegistry caps storage at 100 families per instance without multi-borehole load balancing."),
    ("No automated hardware integration:",
     "No sensor-driven automatic DRY detection; shortage mode is triggered programmatically, not from real borehole telemetry."),
]

for i, (title, desc) in enumerate(limitations):
    top = Inches(1.6 + i * 0.82)
    # Title column
    add_text_box(slide7, Inches(0.9), top, Inches(4.5), Inches(0.7),
                 title, font_size=13, font_color=ACCENT_ORANGE, bold=True)
    # Description
    add_text_box(slide7, Inches(5.5), top, Inches(7.0), Inches(0.7),
                 desc, font_size=11, font_color=DARK_TEXT)

# ============================================================
# SLIDE 8: Recommendations
# ============================================================
slide8 = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide8, WHITE)

add_text_box(slide8, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8),
             "Recommendations & Future Improvements", font_size=30, font_color=DARK_BLUE, bold=True)
add_accent_line(slide8, Inches(0.8), Inches(1.15), Inches(3), MEDIUM_BLUE, Pt(3))

add_shape(slide8, Inches(0.7), Inches(1.4), Inches(11.8), Inches(5.8), fill_color=GRAY_BG, line_color=GRAY_BORDER, line_width=Pt(1))

recommendations = [
    ("Lightweight offline JSON/CSV persistence:",
     "Serialize registered families, queue IDs, stack IDs, borehole status, and turn logs to a local file at exit (still within pure Python standard library json / csv) so real village committees keep history between days."),
    ("Household-weighted or medical-priority slots:",
     "Extend Family metadata with household size or vulnerability flags to grant either proportional volumes or a dedicated priority queue alongside the standard cycle."),
    ("Committee-facing report export:",
     "Save the 7-day TurnRecord table and SimulationSummary to an offline text or CSV ledger for public posting at the water point."),
    ("Flexible missed-turn re-entry rules:",
     "Support recovering all absent families from the previous day or bounding how many consecutive misses keep a family eligible before committee review."),
    ("Hardware threshold simulation:",
     "Model borehole reserve liters decreasing per 20L draw and recharging overnight, triggering DRY automatically when reserve volume falls below one slot."),
    ("Real-time monitoring interface:",
     "Extend the tkinter GUI with web dashboard capabilities (e.g., using Flask stdlib) for live borehole status and turn distribution monitoring."),
]

for i, (title, desc) in enumerate(recommendations):
    top = Inches(1.6 + i * 0.78)
    add_text_box(slide8, Inches(0.9), top, Inches(4.5), Inches(0.7),
                 title, font_size=13, font_color=MEDIUM_BLUE, bold=True)
    add_text_box(slide8, Inches(5.5), top, Inches(7.0), Inches(0.7),
                 desc, font_size=11, font_color=DARK_TEXT)

# ============================================================
# SLIDE 9: References
# ============================================================
slide9 = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide9, WHITE)

add_text_box(slide9, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8),
             "References", font_size=32, font_color=DARK_BLUE, bold=True)
add_accent_line(slide9, Inches(0.8), Inches(1.15), Inches(3), MEDIUM_BLUE, Pt(3))

add_shape(slide9, Inches(0.7), Inches(1.4), Inches(11.8), Inches(5.5), fill_color=GRAY_BG, line_color=GRAY_BORDER, line_width=Pt(1))

refs = [
    ("1.", "Course Handout: ALGO MICROPROJECTS (2026–2027) — Project 3 specification (Water Distribution Rotation — Village Borehole in Far North)."),
    ("2.", "Python 3.10+ Official Documentation — Built-in Types, unittest, ast, and tkinter standard library references (https://docs.python.org/3/)."),
    ("3.", "Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. Introduction to Algorithms (Elementary Data Structures: Linked Lists, Stacks, and Queues)."),
    ("4.", "ISO 5807:1985 — Information processing: Documentation symbols and conventions for data, program and system flowcharts."),
    ("5.", "Draw.io (diagrams.net) & Mermaid Flowchart Syntax References — Visual modeling and diagram export conventions (docs/diagrams/README.md)."),
]

for num, text in refs:
    add_text_box(slide9, Inches(1.0), Inches(1.7), Inches(0.4), Inches(0.3),
                 num, font_size=14, font_color=MEDIUM_BLUE, bold=True)
    add_text_box(slide9, Inches(1.5), Inches(1.7), Inches(10.5), Inches(0.7),
                 text, font_size=12, font_color=DARK_TEXT)

# Save the presentation
output_path = os.path.join(PRESENTATION_DIR, "defense_presentation.pptx")
prs.save(output_path)
print(f"Presentation saved to {output_path}")