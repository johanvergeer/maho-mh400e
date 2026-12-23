# Original electrical installation

What is known about the wiring of the original control cabinet. The cabinet has been emptied, so
nothing can be checked there anymore.

| File                                 | Content                                                         |
|--------------------------------------|-----------------------------------------------------------------|
| [`components.csv`](components.csv)   | Parts with type, maker and place in the schematic               |
| [`terminals.csv`](terminals.csv)     | Terminal strips X2 and X3, with wire colors, bridges and wiring |
| [`cnc-io.csv`](cnc-io.csv)           | Inputs and outputs of the CNC 432                               |
| [`relay-board.csv`](relay-board.csv) | Terminals of relay board 28A1, with the labels from the notes   |

## Sources

- **Schematic**: the scan `manuals.original-schematic` in [`data/index.toml`](../../data/index.toml).
  Sheet 01 is PDF page 4, so add 3 to a sheet number. The parts list is on PDF page 36.
- **Notes**: a spreadsheet made in 2025, before the cabinet was emptied. Part of it may have been
  written by an AI model. Colors, bridges and remarks in `terminals.csv` come from here, and "at the
  time" there means 2025.

Every row was compared with the scan in December 2026 by an AI model, not by a second person. Check
the sheet yourself before you rely on a row for wiring or safety.

## Columns

`status` says how the notes compare with the schematic:

| Status          | Meaning                                                                             |
|-----------------|-------------------------------------------------------------------------------------|
| `matches`       | The connection or part is the same. Colors are not in the schematic                 |
| `differs`       | They disagree. The row keeps the notes, `check` gives the schematic                 |
| `corrected`     | A mistake or gap in the notes. The row has the schematic, `check` says what changed |
| `only in notes` | The schematic does not show it, and it can no longer be checked                     |

A row that `differs` can be a mistake in the notes, or a later change in the cabinet.

- `circuit_paths` are the numbers 1 to 320 along the top of the sheets.
- `layout_sheets` are sheet and grid cell. The sheet was checked, the cell was not.
- `mesa_7i84` belongs to an earlier setup with a Mesa 7i84 card, not to the current design.
- `door_*` columns are the terminals of relay board 28A1 in the cabinet door.
- Terminals 244 to 249 are missing from the notes. See `relay-board.csv` for them.

Axis names are the original ones: **Y is the vertical axis**, which is Z in this project.
