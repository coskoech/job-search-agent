#!/usr/bin/env python3
"""Deterministic quality gate for generated CV and Cover Letter .docx files."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pypdf import PdfReader

AI_CLICHES = [
    "delve",
    "tapestry",
    "testament to",
    "spearheaded synergies",
    "seasoned professional",
    "cutting-edge",
    "game-changer",
    "holistic approach",
    "results-driven professional",
    "dynamic professional",
    "proven track record of excellence",
    "passionate about driving",
    "synergistic",
]


def resolve_font_name(run, para, doc) -> str | None:
    if run.font and run.font.name:
        return run.font.name
    for start_style in (run.style, para.style):
        style = start_style
        seen = set()
        while style is not None and id(style) not in seen:
            seen.add(id(style))
            if style.font and style.font.name:
                return style.font.name
            style = getattr(style, "base_style", None)
    if "Normal" in doc.styles and doc.styles["Normal"].font.name:
        return doc.styles["Normal"].font.name
    return None


def resolve_alignment(para):
    if para.alignment is not None:
        return para.alignment
    style = para.style
    seen = set()
    while style is not None and id(style) not in seen:
        seen.add(id(style))
        if style.paragraph_format and style.paragraph_format.alignment is not None:
            return style.paragraph_format.alignment
        style = getattr(style, "base_style", None)
    return WD_ALIGN_PARAGRAPH.LEFT


def is_heading(para) -> bool:
    name = (para.style.name or "").lower() if para.style else ""
    return any(k in name for k in ("heading", "title", "subtitle"))


def count_pages_via_libreoffice(docx_path: Path) -> tuple[int | None, str | None]:
    lo = shutil.which("libreoffice") or shutil.which("soffice")
    if not lo:
        return None, "LibreOffice not installed; unable to verify exact page count."
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        profile_uri = (tmp / "lo_profile").as_uri()
        cmd = [
            lo,
            f"-env:UserInstallation={profile_uri}",
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            str(tmp),
            str(docx_path.resolve()),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        pdf_path = tmp / f"{docx_path.stem}.pdf"
        if res.returncode != 0 or not pdf_path.exists():
            return None, f"LibreOffice PDF conversion failed: {res.stderr.strip()}"
        reader = PdfReader(str(pdf_path))
        return len(reader.pages), None


def load_blocklist(path: Path) -> list[str]:
    if not path.exists():
        return []
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            items.append(s)
    return items


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True, help="Path to .docx file")
    parser.add_argument("--type", choices=["cv", "cover_letter"], required=True)
    parser.add_argument("--blocklist", default="reference/client_blocklist.txt")
    parser.add_argument("--allow-clients", action="store_true")
    parser.add_argument("--named-refs-required", action="store_true")
    args = parser.parse_args()

    docx_path = Path(args.file)
    if not docx_path.exists():
        print(json.dumps({"passed": False, "errors": [f"File not found: {docx_path}"]}))
        sys.exit(1)

    doc = Document(str(docx_path))
    errors: list[str] = []
    warnings: list[str] = []
    all_text_chunks: list[str] = []

    non_georgia_samples = []
    unjustified_samples = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        all_text_chunks.append(text)
        for run in para.runs:
            if not run.text.strip():
                continue
            fname = resolve_font_name(run, para, doc)
            if fname is None or fname.lower() != "georgia":
                non_georgia_samples.append(f"'{run.text.strip()[:30]}' ({fname})")
        if not is_heading(para) and len(text) >= 85:
            if resolve_alignment(para) != WD_ALIGN_PARAGRAPH.JUSTIFY:
                unjustified_samples.append(text[:50])

    non_left_table_samples = []
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    text = para.text.strip()
                    if not text:
                        continue
                    all_text_chunks.append(text)
                    for run in para.runs:
                        if not run.text.strip():
                            continue
                        fname = resolve_font_name(run, para, doc)
                        if fname is None or fname.lower() != "georgia":
                            non_georgia_samples.append(f"[table] '{run.text.strip()[:25]}' ({fname})")
                    if resolve_alignment(para) != WD_ALIGN_PARAGRAPH.LEFT:
                        non_left_table_samples.append(text[:40])

    for section in doc.sections:
        for hf in (section.header, section.footer):
            for para in hf.paragraphs:
                text = para.text.strip()
                if not text:
                    continue
                all_text_chunks.append(text)
                for run in para.runs:
                    if not run.text.strip():
                        continue
                    fname = resolve_font_name(run, para, doc)
                    if fname is None or fname.lower() != "georgia":
                        non_georgia_samples.append(f"[header/footer] '{run.text.strip()[:25]}' ({fname})")

    if non_georgia_samples:
        errors.append(f"Non-Georgia font found in {len(non_georgia_samples)} runs, e.g.: {non_georgia_samples[:5]}")
    if unjustified_samples:
        errors.append(f"Body paragraphs not justified ({len(unjustified_samples)}), e.g.: {unjustified_samples[:3]}")
    if non_left_table_samples:
        errors.append(f"Table cells not left-aligned ({len(non_left_table_samples)}), e.g.: {non_left_table_samples[:3]}")

    full_text = "\n".join(all_text_chunks)
    full_lower = full_text.lower()

    max_pages = 3 if args.type == "cv" else 1
    pages, lo_err = count_pages_via_libreoffice(docx_path)
    if lo_err:
        errors.append(lo_err)
    elif pages is not None and pages > max_pages:
        errors.append(f"Page limit exceeded: rendered {pages} pages (max allowed: {max_pages}).")

    if not args.allow_clients:
        leaked = []
        for client in load_blocklist(Path(args.blocklist)):
            if re.search(rf"\b{re.escape(client)}\b", full_text, flags=re.IGNORECASE):
                leaked.append(client)
        if leaked:
            errors.append(f"Client anonymization violation — found blocklisted names: {leaked}")

    if args.type == "cover_letter":
        if "dear hiring manager" in full_lower:
            errors.append("Forbidden salutation 'Dear Hiring Manager' detected. Use 'Dear Sir/Madam,'.")
        if "dear sir/madam" not in full_lower:
            errors.append("Missing required salutation 'Dear Sir/Madam,'.")
        if "[verify recruiter address]" in full_lower:
            warnings.append("Unverified recruiter address placeholder present — flag in daily email.")
    elif args.type == "cv":
        if not args.named_refs_required:
            if "professional references available upon request" not in full_lower:
                errors.append(
                    "Missing exact references text: 'Professional references available upon request.'"
                )

    found_cliches = [c for c in AI_CLICHES if c in full_lower]
    if found_cliches:
        errors.append(f"AI-sounding clichés detected: {found_cliches}")
    em_dash_limit = 3 if args.type == "cover_letter" else 6
    em_dashes = full_text.count("—")
    if em_dashes > em_dash_limit:
        warnings.append(f"High em-dash count ({em_dashes}); consider simplifying punctuation for natural tone.")

    result = {
        "passed": len(errors) == 0,
        "file": str(docx_path),
        "type": args.type,
        "pages": pages,
        "max_pages": max_pages,
        "errors": errors,
        "warnings": warnings,
    }
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
