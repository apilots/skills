---
name: pdf
description: Read, create, merge, split, and inspect PDF files in Talos using pypdf, pdfplumber, ReportLab, and optional local renderers or OCR tools.
license: Apache-2.0
metadata:
  author: Talos contributors
---

# PDF Workflows in Talos

This independently written skill replaces the previously bundled restricted PDF implementation. Use open libraries and the tools actually installed on the selected Worker.

## Choose the operation

- Inspect pages, metadata, forms, encryption, and page geometry with `pypdf`.
- Extract selectable text and inspect table geometry with `pdfplumber`; verify columns and reading order against page images.
- Create new pages with ReportLab using explicit page sizes, margins, and embedded fonts when available.
- Render with an installed PDF renderer such as Poppler for visual checks. Scanned pages need an available OCR tool such as OCRmyPDF or Tesseract; identify the required language before OCR.

Work in the Worker workspace. Keep source files and save an output copy unless replacement was requested. Use the current client's file preview/download features when available, and return the output path. Talos product and documentation: https://talos.love and https://docs.talos.love/.

## Create, merge, and verify

Run the example with `uv run --with pypdf --with reportlab python your_script.py`:

```python
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader, PdfWriter

output = Path("output")
output.mkdir(exist_ok=True)
source = output / "talos-page.pdf"
page = canvas.Canvas(str(source), pagesize=A4)
page.setTitle("Project report")
page.drawString(54, A4[1] - 64, "Talos project report")
page.save()
reader = PdfReader(source)
assert len(reader.pages) == 1
assert "Talos project report" in reader.pages[0].extract_text()
writer = PdfWriter()
writer.append(source)
writer.append(source)
merged = output / "talos-merged.pdf"
with merged.open("wb") as stream:
    writer.write(stream)
assert len(PdfReader(merged).pages) == 2
print(merged.resolve())
```

For splitting, select the requested page range, add those pages to a new `PdfWriter`, and check its page count. User-facing page numbers normally start at one; library indices start at zero. For forms, inspect field names before filling and verify the saved field values and visible appearances.

## Quality checks

Check page count, page size, expected text, and intended metadata after writing. Render the affected pages when possible and inspect for missing glyphs, clipping, unexpected rotation, or shifted overlays. Extraction is not a layout renderer, and OCR output is not evidence that the image text was recognized correctly.

References: https://pypdf.readthedocs.io/ , https://github.com/jsvine/pdfplumber , https://docs.reportlab.com/ .
