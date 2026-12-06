---
name: document-tailor
description: Generates Georgia-formatted, anonymized, human-sounding Word (.docx) CVs (<= 3 pages) and optional Cover Letters (== 1 page, recruiter-first address, Dear Sir/Madam,) for Strong Fit roles, validates via scripts/verify_docx.py, and uploads to Google Drive.
---

# Document Tailor Workflow

Triggered automatically for **Strong Fit** Category 1 roles, or on demand when the user approves a Moderate Fit role with additional verified evidence.

## 1. Preparation
- Create a staging folder: `outputs/YYYY-MM-DD_<ShortOrg>_<ShortRole>/` using filesystem-safe characters only.
- Save the full JD text to `JD.txt` inside the staging folder.
- Read `reference/master_cv.md` and `reference/client_blocklist.txt`.

## 2. Build Tailored CV (`.docx`, Max 3 Pages)
- Clone `templates/cv_template.docx` as the base shell (never modify the original template).
- Reorder and sharpen bullet points to highlight the JD's top priorities using ONLY verified facts, dates, employers, and metrics from `reference/master_cv.md` (plus any explicit extra evidence the user provided for a Moderate Fit upgrade).
- **Client Anonymization:** Replace every client name listed in `reference/client_blocklist.txt` with a credible sector/scale descriptor (e.g., *"a Tier-1 East African commercial bank"*), preserving verified quantitative metrics—unless the user explicitly instructs otherwise for this specific role.
- **References Section:** Set to exactly `Professional references available upon request.` unless the JD explicitly mandates named referees (if mandated, keep the placeholder and add a warning flag for the daily briefing).
- **Programmatic Formatting (`python-docx`):**
  - Set `Normal` style and every run across body, tables, headers, and footers to `font.name = "Georgia"`.
  - Set body paragraphs (`len >= 85` characters outside headings/tables) to `WD_ALIGN_PARAGRAPH.JUSTIFY`.
  - Set ALL table cell paragraphs to `WD_ALIGN_PARAGRAPH.LEFT`.
- Save as `CV_<CandidateName>_<ShortOrg>_<ShortRole>.docx`.

## 3. Build Cover Letter (ONLY if Required/Requested on JD — Strictly 1 Page)
- Clone `templates/cover_letter_template.docx`.
- **Recipient Address Research (Recruiter-First Rule):**
  1. If a third-party **recruiter or search firm** is recruiting on behalf of an employer, research the **recruiter's** official physical/postal address for the relevant hiring office online and address the cover letter to the recruiter.
  2. If direct-hire, research and use the **employer's** official physical/postal address for the relevant office.
  3. Never fabricate an address. If unverifiable, insert `[Verify Recruiter Address]` in the address block.
- **Salutation:** Always write `Dear Sir/Madam,` (NEVER `Dear Hiring Manager`).
- **Prose Quality:** Write 3–4 crisp, natural, human-sounding paragraphs linking 2–3 verified achievements directly to the role's priorities. Avoid robotic CV recapping and all AI clichés.
- Enforce `Georgia` font throughout and `WD_ALIGN_PARAGRAPH.JUSTIFY` on body paragraphs (keep date, address block, subject line, salutation, and sign-off left-aligned).
- Save as `Cover_Letter_<CandidateName>_<ShortOrg>_<ShortRole>.docx`.

## 4. Mandatory Validation Loop
1. Run:
   - `.venv/bin/python scripts/verify_docx.py --file "<cv_path>" --type cv`
   - If a cover letter was generated: `.venv/bin/python scripts/verify_docx.py --file "<cl_path>" --type cover_letter`
2. If exit code is non-zero (page count exceeded, non-Georgia font run, alignment error, leaked client name, forbidden salutation, or AI cliché):
   - Fix every reported error and re-run `verify_docx.py` (up to 3 iterations) until exit code is `0`.
   - If still failing after 3 iterations, do NOT upload broken files; log the exact failure notes via `tracker.py update` so the daily briefing alerts the user.

## 5. Upload to Google Drive & Update Ledger
1. Using **Google Drive MCP**, create `Job-Search/02_Generated_Applications/YYYY-MM-DD_<ShortOrg>_<ShortRole>/` and upload the validated `.docx` file(s) plus `JD.txt`.
2. Copy the Google Drive folder URL and run:
   `TZ=Africa/Nairobi .venv/bin/python scripts/tracker.py update --key "<key>" --drive-url "<drive_folder_url>" --notes "<fit summary + any warnings such as [Verify Recruiter Address] or named referees required>"`
