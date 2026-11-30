---
name: docx
description: Create, read, and edit Word documents in Talos using python-docx and standard OOXML tools. Use for .docx deliverables, structured reports, tables, and document revisions.
license: Apache-2.0
metadata:
  author: Talos contributors
---

# Word Documents in Talos

This is an independently written Talos workflow using open tools. It replaces the previously bundled restricted document skill and does not reuse its scripts or templates.

## Workspace and tools

Work in the selected Worker's workspace and return the resulting file path in the conversation. Use a client preview or download capability when available. Product entry: https://talos.love; online client: https://agent.talos.love.

Use `python-docx` for paragraphs, headings, tables, sections, images, and headers/footers. Install dependencies in an isolated environment, for example `uv run --with python-docx python your_script.py`. Keep existing files and write revisions to a new path unless overwriting is requested.

## Create and inspect

Confirm the audience, content, and requested page format from the task. Use named heading styles, consistent spacing, appropriate page margins, and tables with clear headers. Add alternative text or a nearby description for informative images where the format supports it.

The following runnable example creates a document and verifies its contents after reopening:

```python
from pathlib import Path
from docx import Document
from docx.shared import Inches

output = Path("output")
output.mkdir(exist_ok=True)
path = output / "talos-report.docx"
document = Document()
section = document.sections[0]
section.top_margin = section.bottom_margin = Inches(0.8)
document.add_heading("Project report", level=0)
document.add_heading("Progress", level=1)
document.add_paragraph("The agreed milestone is complete.")
table = document.add_table(rows=1, cols=2)
table.rows[0].cells[0].text = "Item"
table.rows[0].cells[1].text = "Status"
cells = table.add_row().cells
cells[0].text, cells[1].text = "Review", "Complete"
document.save(path)
reopened = Document(path)
assert reopened.tables[0].cell(1, 1).text == "Complete"
assert any(p.text == "Progress" for p in reopened.paragraphs)
print(path.resolve())
```

For extraction, read `Document(path).paragraphs` and `.tables`. Headers, footers, text boxes, comments, and revisions can require separate OOXML inspection; do not claim body paragraphs represent all content.

## Editing and delivery

Edit the smallest relevant runs when preserving formatting matters. Assigning `paragraph.text` recreates its runs and can discard character styling or links. Do not claim tracked changes or comments were preserved without inspecting the corresponding package parts. Use an OOXML-aware implementation for features python-docx does not expose.

Reopen the result and check requested text, table values, section settings, and media. When an installed office renderer is available, export to PDF in a temporary directory and inspect page images for clipping and pagination. A successful save alone does not prove visual correctness. Report when visual rendering was unavailable.

Reference: https://python-docx.readthedocs.io/ . Follow the target environment's dependency and font conventions.
