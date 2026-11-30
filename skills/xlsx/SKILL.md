---
name: xlsx
description: Create, clean, analyze, and edit spreadsheet files in Talos using openpyxl and Python CSV tools. Use for .xlsx/.xlsm, formulas, formatting, charts, and CSV or TSV deliverables.
license: Apache-2.0
metadata:
  author: Talos contributors
---

# Spreadsheets in Talos

This independently written skill replaces the previously bundled restricted spreadsheet implementation. Use open tooling in the selected Worker's workspace and return the resulting file path. Product: https://talos.love; documentation: https://docs.talos.love/.

## Inspect before editing

Identify the sheet, header rows, column types, units, and requested output. Preserve unrelated sheets, formulas, formatting, and named ranges. For `.xlsm`, use `keep_vba=True` when loading and save with the matching extension; verify macros separately. Legacy `.xls` requires a compatible reader or an explicitly chosen conversion.

Use `openpyxl` for Excel OOXML files and Python's `csv` module for CSV/TSV with explicit encoding and delimiter. Choose an analytical library only when it materially helps; do not add a dependency merely to change a few cells.

## Create and verify

Run with `uv run --with openpyxl python your_script.py`:

```python
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

output = Path("output")
output.mkdir(exist_ok=True)
path = output / "talos-budget.xlsx"
workbook = Workbook()
sheet = workbook.active
sheet.title = "Budget"
sheet.append(["Item", "Quantity", "Unit cost", "Total"])
sheet.append(["Research", 3, 20, "=B2*C2"])
sheet.append(["Design", 2, 30, "=B3*C3"])
sheet.append(["Grand total", None, None, "=SUM(D2:D3)"])
for cell in sheet[1]:
    cell.font = Font(bold=True)
for row in sheet.iter_rows(min_row=2, max_row=4, min_col=3, max_col=4):
    for cell in row:
        cell.number_format = '#,##0.00'
sheet.freeze_panes = "A2"
sheet.column_dimensions["A"].width = 24
workbook.save(path)
check = load_workbook(path, data_only=False)
assert check["Budget"]["D4"].value == "=SUM(D2:D3)"
assert check["Budget"]["B2"].value * check["Budget"]["C2"].value == 60
print(path.resolve())
```

## Formula and data checks

`openpyxl` writes formulas but does not calculate them. `data_only=True` reads cached values that may be missing or stale. When calculated results are required, use an available spreadsheet calculation engine, save its recalculated output, and reopen that file. State clearly when only formula structure was verified.

Check formula ranges, relative/absolute references, dates, blank cells, numeric types, and units. Compare representative results with independently computed values. After recalculation, inspect for spreadsheet errors and missing caches. For CSV, preserve leading zeros and clarify how date or identifier columns should be represented.

Review readability, column widths, number formats, chart labels, and filters. Use an available office renderer or spreadsheet preview when layout matters; do not claim a visual check from reopening alone.

Reference: https://openpyxl.readthedocs.io/ .
