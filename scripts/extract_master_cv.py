#!/usr/bin/env python3
"""Convert reference/master_cv.docx into a clean, ordered reference/master_cv.md mirror."""
from __future__ import annotations

import argparse
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph


def extract_paragraph_text(para: Paragraph, doc: Document) -> str:
    parts: list[str] = []
    for child in para._element:
        if child.tag == qn("w:r"):
            parts.append("".join(t.text or "" for t in child.findall(qn("w:t"))))
        elif child.tag == qn("w:hyperlink"):
            r_id = child.get(qn("r:id"))
            link_text = "".join(
                t.text or "" for t in child.findall(f".//{qn('w:t')}")
            ).strip()
            url = (
                doc.part.rels[r_id].target_ref
                if r_id and r_id in doc.part.rels
                else ""
            )
            if link_text and url:
                parts.append(f"[{link_text}]({url})")
            elif link_text:
                parts.append(link_text)
    combined = "".join(parts).strip()
    return combined if combined else para.text.strip()


def is_list_paragraph(para: Paragraph) -> bool:
    style_name = (para.style.name or "").lower() if para.style else ""
    if "list" in style_name or "bullet" in style_name:
        return True
    p_pr = para._element.find(qn("w:pPr"))
    return p_pr is not None and p_pr.find(qn("w:numPr")) is not None


def format_table(table: Table) -> str:
    rows = []
    for row in table.rows:
        cells = [
            " ".join(cell.text.strip().splitlines()).replace("|", "\\|")
            for cell in row.cells
        ]
        rows.append(cells)
    if not rows:
        return ""
    col_count = max(len(r) for r in rows)
    normalized = [r + [""] * (col_count - len(r)) for r in rows]
    lines = [
        "| " + " | ".join(normalized[0]) + " |",
        "| " + " | ".join(["---"] * col_count) + " |",
    ]
    for r in normalized[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def convert_docx_to_md(docx_path: Path, md_path: Path) -> None:
    doc = Document(str(docx_path))
    blocks: list[str] = []

    for child in doc.element.body.iterchildren():
        if isinstance(child, CT_P):
            para = Paragraph(child, doc)
            text = extract_paragraph_text(para, doc)
            if not text:
                continue
            style_name = (para.style.name or "") if para.style else ""
            if style_name.startswith("Heading 1") or style_name == "Title":
                blocks.append(f"# {text}")
            elif style_name.startswith("Heading 2"):
                blocks.append(f"## {text}")
            elif style_name.startswith("Heading 3"):
                blocks.append(f"### {text}")
            elif is_list_paragraph(para):
                blocks.append(f"- {text}")
            else:
                blocks.append(text)
        elif isinstance(child, CT_Tbl):
            tbl_md = format_table(Table(child, doc))
            if tbl_md:
                blocks.append(tbl_md)

    md_path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    print(f"Converted {docx_path} -> {md_path} ({len(blocks)} blocks)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="reference/master_cv.docx")
    parser.add_argument("--output", default="reference/master_cv.md")
    args = parser.parse_args()
    convert_docx_to_md(Path(args.input), Path(args.output))


if __name__ == "__main__":
    main()
