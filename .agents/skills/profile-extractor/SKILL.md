---
name: profile-extractor
description: One-time (or on CV update) bootstrap that pulls the untouched Master CV .docx from Google Drive into reference/, generates reference/master_cv.md, extracts candidate_profile.json, and builds client_blocklist.txt for human review.
---

# Profile Extractor Workflow

1. **Fetch Master Files from Google Drive MCP:**
   - Locate `Job-Search/01_Master_Reference` in Google Drive.
   - Download the Master CV `.docx` to `reference/master_cv.docx` (do NOT edit or rename the Drive original).
   - Download the sample CV PDF and Cover Letter PDF templates to `outputs/_bootstrap_templates/` temporarily for layout inspection.

2. **Generate Clean Markdown Mirror:**
   - Run `.venv/bin/python scripts/extract_master_cv.py --input reference/master_cv.docx --output reference/master_cv.md`.

3. **Build `reference/candidate_profile.json`:**
   - Read `reference/master_cv.md` completely.
   - Write valid JSON to `reference/candidate_profile.json` containing:
     - `seniority_band`: inferred leadership/career level
     - `target_role_families`: list of target role families derived strictly from verified CV evidence
     - `core_domains`: industries and functional domains demonstrated
     - `geographies_and_work_modes`: inferred base regions, cross-border markets, and remote eligibility
     - `languages`: fluent/native languages
     - `category2_niches`: consulting, advisory, linguistic QC, and AI-training domain niches supported by the CV (for Micro1, Turing, OpenTrain, and comparable platforms)
     - `hard_disqualifiers`: clearly misaligned roles (e.g., entry-level internships, statutory licenses not held in CV)

4. **Build `reference/client_blocklist.txt`:**
   - Extract all specific client organizations named inside project/consulting bullets in `reference/master_cv.md`.
   - Separate direct employers from advisory clients: include advisory/consulting client names one per line (with a `#` header comment explaining how to edit) so the user can review and confirm which names must always be anonymized.

5. **Initialize SQLite Ledger:**
   - Run `TZ=Africa/Nairobi .venv/bin/python scripts/tracker.py init`.

6. **Pause for Human Review:**
   - Show a concise summary of `reference/candidate_profile.json` and `reference/client_blocklist.txt` and ask the user to verify both before locking `reference/`.
