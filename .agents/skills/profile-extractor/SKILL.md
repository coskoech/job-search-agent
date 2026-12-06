---
name: profile-extractor
description: One-time (or on CV/template update) bootstrap that pulls the untouched Master CV .docx and multiple CV/Cover Letter .docx templates from Google Drive, generates reference/master_cv.md, candidate_profile.json, client_blocklist.txt, and templates/template_catalog.json for human review.
---

# Profile Extractor Workflow

1. **Inventory Google Drive `Job-Search/01_Master_Reference`:**
   - List all `.docx` files in `Job-Search/01_Master_Reference` via Google Drive MCP.
   - Clearly identify which single `.docx` is the detailed Master CV, which 3 `.docx` files are CV templates, and which 2 `.docx` files are Cover Letter templates. If any filename is ambiguous, stop and ask the user to confirm before downloading.

2. **Download Untouched Copies:**
   - Download the Master CV `.docx` to `reference/master_cv.docx` (never edit the Drive original).
   - Download the 3 CV templates into `templates/` using clean filenames prefixed with `cv_` (e.g., `templates/cv_1_<short_style>.docx`).
   - Download the 2 Cover Letter templates into `templates/` using clean filenames prefixed with `cl_` (e.g., `templates/cl_1_<short_style>.docx`).
   - Keep all `.docx` templates flat inside `templates/` (no subfolders) so `.antigravityignore` excludes them automatically.

3. **Generate Clean Markdown Mirror of Master CV:**
   - Run `.venv/bin/python scripts/extract_master_cv.py --input reference/master_cv.docx --output reference/master_cv.md`.

4. **Inspect Templates & Build `templates/template_catalog.json`:**
   - Use Python (`python-docx`) to inspect the sections, layout structure, tables, color palette, and existing fonts of all 5 `.docx` templates in `templates/`.
   - Write `templates/template_catalog.json` with an entry for each template containing:
     - `filename`: exact filename inside `templates/`
     - `type`: `"cv"` or `"cover_letter"`
     - `style_summary`: concise visual/layout description (e.g., minimalist modern, classic corporate, table-accented executive)
     - `best_for`: target sectors/roles where this layout fits best
     - `paired_cover_letter` (for CV entries): which of the 2 `cl_*.docx` templates matches it best visually
     - `needs_style_normalization`: `true` if the template currently contains non-Georgia fonts or non-standard alignments (noting that `document-tailor` will normalize cloned outputs programmatically)

5. **Build `reference/candidate_profile.json` and `reference/client_blocklist.txt`:**
   - Read `reference/master_cv.md` thoroughly.
   - Write `reference/candidate_profile.json` (`seniority_band`, `target_role_families`, `core_domains`, `geographies_and_work_modes`, `languages`, `category2_niches`, `hard_disqualifiers`).
   - Write `reference/client_blocklist.txt` listing advisory/consulting client names to anonymize (one per line, keeping direct employers separate).

6. **Initialize SQLite Ledger:**
   - Run `TZ=Africa/Nairobi .venv/bin/python scripts/tracker.py init`.

7. **Pause for Human Review:**
   - Display `reference/candidate_profile.json`, `reference/client_blocklist.txt`, and `templates/template_catalog.json` so the user can review and confirm before locking `reference/` and `templates/`.
