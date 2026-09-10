"""Convert a response-to-reviewers Markdown letter to .docx (python-docx).

Mirrors the R1 letter format (paper/submission/response-to-reviewers.docx):
US Letter, margins 1.25"/1.0", Calibri 11 pt, Heading 1/2, table style
"Light Grid Accent 1". Supports: #/## headings, paragraphs, pipe tables,
horizontal rules, and inline **bold**, *italic*, `code`.

Usage: python paper/build_letter_docx.py <input.md> <output.docx>
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

# Text width 6.0" (8.5" minus 2 x 1.25"). Summary-of-Changes table:
# Point / Issue / Change / Location.
COLUMN_WIDTHS = {4: [Inches(0.9), Inches(1.6), Inches(2.6), Inches(0.9)]}

INLINE_RE = re.compile(r"(\*\*.+?\*\*|\*(?!\s).+?(?<!\s)\*|`[^`]+`)")


def add_inline_runs(paragraph, text: str, base_bold: bool = False) -> None:
    for token in INLINE_RE.split(text):
        if not token:
            continue
        if token.startswith("**") and token.endswith("**"):
            run = paragraph.add_run(token[2:-2])
            run.bold = True
        elif token.startswith("`") and token.endswith("`"):
            run = paragraph.add_run(token[1:-1])
            run.font.name = "Consolas"
        elif token.startswith("*") and token.endswith("*") and len(token) > 2:
            run = paragraph.add_run(token[1:-1])
            run.italic = True
        else:
            run = paragraph.add_run(token)
        if base_bold:
            run.bold = True


def add_horizontal_rule(doc) -> None:
    paragraph = doc.add_paragraph()
    p_pr = paragraph._p.get_or_add_pPr()
    border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "999999")
    border.append(bottom)
    p_pr.append(border)


def split_table_row(line: str) -> list[str]:
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


def is_separator_row(line: str) -> bool:
    return bool(re.match(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?$", line.strip()))


def add_table(doc, rows: list[list[str]]) -> None:
    header, body = rows[0], rows[1:]
    table = doc.add_table(rows=1, cols=len(header))
    table.style = doc.styles["Light Grid Accent 1"]
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, cell_text in enumerate(header):
        cell = table.rows[0].cells[idx]
        cell.text = ""
        add_inline_runs(cell.paragraphs[0], cell_text, base_bold=True)
    for row in body:
        cells = table.add_row().cells
        for idx in range(len(header)):
            cells[idx].text = ""
            add_inline_runs(cells[idx].paragraphs[0], row[idx] if idx < len(row) else "")
    widths = COLUMN_WIDTHS.get(len(header), [Inches(6.0 / len(header))] * len(header))
    table.autofit = False
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = widths[idx]
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(9)
    doc.add_paragraph()


def build(md_path: Path, out_path: Path) -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.left_margin = section.right_margin = Inches(1.25)
    section.top_margin = section.bottom_margin = Inches(1.0)
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)

    lines = md_path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        stripped = lines[i].strip()
        if not stripped:
            i += 1
            continue
        if stripped.startswith("|"):
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if not is_separator_row(lines[i]):
                    rows.append(split_table_row(lines[i]))
                i += 1
            add_table(doc, rows)
            continue
        if stripped == "---":
            add_horizontal_rule(doc)
            i += 1
            continue
        heading = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if heading:
            paragraph = doc.add_heading("", level=len(heading.group(1)))
            add_inline_runs(paragraph, heading.group(2))
            i += 1
            continue
        paragraph = doc.add_paragraph()
        add_inline_runs(paragraph, stripped)
        paragraph.paragraph_format.space_after = Pt(8)
        i += 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)
    print(f"wrote {out_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    build(Path(sys.argv[1]), Path(sys.argv[2]))
