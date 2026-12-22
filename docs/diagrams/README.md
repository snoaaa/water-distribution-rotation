# Diagrams Folder (`docs/diagrams/`)

Store all official project diagrams (flowcharts and data-structure pointer diagrams) here using standard, editable formats:

## Recommended Tools

1. **Draw.io (`diagrams.net` / VS Code Draw.io Integration)** — Primary tool for official flowcharts and linked-pointer diagrams.
   - Always commit **both**:
     - Editable source: `<name>.drawio`
     - Crisp export for Markdown & PowerPoint: `<name>.svg` and/or `<name>.png` (transparent or white background, 2x/high-DPI for slides)
2. **Mermaid** — Used inside `docs/*.md` and `README.md` for lightweight inline diagrams rendered natively by GitHub.

## Standard Flowchart Symbols (ISO 5807)

- **Oval / Terminator:** `Start` and `End`
- **Parallelogram:** Input / Output (menu selection, console display, reports)
- **Rectangle:** Process step (serve 20L, pointer update, push to Stack)
- **Diamond:** Decision branch (`Borehole DRY?`, `Family present?`, `Queue empty?`)
- **Arrows:** Clear directional flow (`Yes` / `No` labels on every decision branch)

## Diagram Files

| Source (edit in draw.io) | Exports | Shows |
|--------------------------|---------|-------|
| `01_main_menu_flow.drawio` | `.svg`, `.png` (2x) | Offline console menu loop & option dispatch |
| `02_turn_rotation_flow.drawio` | `.svg`, `.png` (2x) | `ServeNextTurn`: dry pause / 20L + rotate / missed -> Stack |
| `03_simulation_flow.drawio` | `.svg`, `.png` (2x) | 7 days x 3 turns/day loop and summary report |
| `04_pointer_structures_diagram.drawio` | `.svg`, `.png` (2x) | `Node`, `CircularQueue` (`rear.next -> front`), `Stack` (`top`) |

After editing a `.drawio` file, re-export both images (File -> Export as -> SVG / PNG at 200% zoom) so Markdown and slides stay in sync with the source.
