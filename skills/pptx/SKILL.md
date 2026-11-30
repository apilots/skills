---
name: pptx
description: Create, inspect, and update PowerPoint presentations in Talos using python-pptx and optional office rendering. Use for .pptx slide decks, layouts, charts, tables, and speaker-facing content.
license: Apache-2.0
metadata:
  author: Talos contributors
---

# Presentations in Talos

This independently written workflow replaces the previously bundled restricted presentation implementation. Use `python-pptx` and openly licensed assets; retain applicable licenses for fonts, images, and templates supplied by the user or project.

## Plan and build

Determine the audience, decision, slide count, and whether a reference deck controls the design. Inspect the reference's slide size, layouts, theme, and content before editing. Preserve its visual system unless redesign was requested. Use the Talos brand-guidelines skill only for Talos-branded work.

Build in the selected Worker workspace and return the `.pptx` path. A client preview is optional and depends on available capabilities; do not assume a specific presentation viewer. Talos entry: https://talos.love; online client: https://agent.talos.love.

Install `python-pptx` in an isolated environment. Run this minimal example with `uv run --with python-pptx python your_script.py`:

```python
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt

output = Path("output")
output.mkdir(exist_ok=True)
path = output / "talos-briefing.pptx"
deck = Presentation()
deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
slide = deck.slides.add_slide(deck.slide_layouts[6])
box = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.7), Inches(1.2))
paragraph = box.text_frame.paragraphs[0]
paragraph.text = "Project briefing"
paragraph.font.size = Pt(36)
body = slide.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.7), Inches(3.5))
body.text_frame.word_wrap = True
body.text_frame.paragraphs[0].text = "Decision: approve the next milestone."
body.text_frame.paragraphs[0].font.size = Pt(24)
deck.save(path)
reopened = Presentation(path)
assert len(reopened.slides) == 1
assert any(shape.has_text_frame and "Project briefing" in shape.text for shape in reopened.slides[0].shapes)
print(path.resolve())
```

## Read and edit

Extract text from shapes with `has_text_frame`, inspect tables separately, and inspect chart series and embedded workbooks when numeric values matter. Grouped shapes require traversal of their child shapes. Treat notes, master/layout objects, media, transitions, and animations as separate content.

Change only the requested slides or shapes. Avoid replacing complete text frames when retaining run-level styling matters. Do not claim animation, notes, theme, or media fidelity from a text-only comparison.

## Verify and deliver

Reopen the file and check slide count, requested text, numeric values, and image references. Check shape bounds against slide dimensions. When an installed office renderer is available, render every changed slide and inspect at presentation scale for text overflow, collisions, contrast, and missing fonts. Report unavailable visual verification and any unsupported feature that was not preserved.

Reference: https://python-pptx.readthedocs.io/ .
