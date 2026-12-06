# Job Search Automation Workspace — Constitution

## 1. Mission & Model Roles
- **Orchestrator (Gemini 4 Neon — Medium):** Plans runs, delegates parallel scouting, scores job fit, drafts human-sounding prose, and compiles the daily Gmail briefing.
- **Executor (Gemini 4 Hydrogen — High):** Runs Python scripts (`extract_master_cv.py`, `tracker.py`, `verify_docx.py`), builds `.docx` documents, converts PDFs for page verification, and handles Google Drive/Gmail MCP operations.

## 2. Hard Safety & Ground-Truth Rules
1. **Immutable Reference Rule:** NEVER edit, overwrite, rename, or delete any file in `reference/` or `templates/`, nor the master files in Google Drive `Job-Search/01_Master_Reference`.
2. **Zero Fabrication:** Every role, date, degree, metric, project, and skill in any generated CV or cover letter MUST trace directly to `reference/master_cv.md`. Never invent employers, achievements, dates, or qualifications.
3. **Deduplication First:** Before fetching a JD or alerting the user, always check `.venv/bin/python scripts/tracker.py exists`. Every processed item must be logged via `.venv/bin/python scripts/tracker.py add`.
4. **Remote Ledger Persistence:** Because Remote Projects start from a fresh Git clone on each run, commit and push `data/tracker.db` to `main` at the end of every daily automation run after sending the briefing email.
5. **No Automated LinkedIn Logins:** Never attempt to log in to LinkedIn with credentials or bypass authwalls. If a LinkedIn JD cannot be resolved via a public listing or the employer/recruiter's public careers portal, log it as `manual` so the user gets the link in the daily briefing.

## 3. Opportunity Categories
- **Category 1 — Employment Opportunities:** Ingested from Gmail label `Job-Alerts` (LinkedIn, Fuzu, etc.) and resolved to full public JDs. Evaluated against `reference/candidate_profile.json` and `reference/master_cv.md`.
  - **Strong Fit (score >= 80, no hard disqualifiers):** Automatically generate customized CV (`.docx`) and Cover Letter (`.docx`, ONLY if required or requested by the JD), pass `scripts/verify_docx.py`, and upload to Google Drive `Job-Search/02_Generated_Applications/YYYY-MM-DD_Org_Role/`.
  - **Moderate Fit (score 60–79, or 1–2 addressable gaps):** Do NOT generate documents yet. Record matched strengths, exact missing requirements, and targeted mitigation questions for the daily briefing.
  - **Low Fit (score < 60, or hard disqualifier):** Log silently in `data/tracker.db`; omit from email.
- **Category 2 — Consulting & AI Training Opportunities:** Scouted daily from Micro1, Turing, OpenTrain, and domain-aligned consulting/AI-training boards derived from `reference/candidate_profile.json`. Highlight in the daily briefing with direct links and relevance notes. NEVER generate a CV or cover letter for Category 2.

## 4. Mandatory Document Standards (Enforced by `scripts/verify_docx.py`)
- **Output Format:** Editable Microsoft Word (`.docx`) built by selecting the best-fit CV template (and its visually paired Cover Letter template, when required) from `templates/` using `templates/template_catalog.json`.
- **Typography & Alignment:** `Georgia` font throughout. Body paragraphs MUST be **justified**. All table contents MUST be **left-aligned**.
- **Page Limits:**
  - CV: **Maximum 3 pages** (strictly <= 3 pages).
  - Cover Letter: **Strictly 1 page** (== 1 page).
- **Cover Letter Recipient Address Priority:**
  1. If a third-party **recruiter or search firm** is recruiting on behalf of an employer, research and use the **recruiter's** official physical/postal address.
  2. If direct-hire, research and use the **employer's** official physical/postal address for the relevant office.
  3. Never invent an address. If unverifiable, write `[Verify Recruiter Address]` in the address block and flag it explicitly in the daily email.
- **Salutation:** Always use `Dear Sir/Madam,` — NEVER use `Dear Hiring Manager`.
- **Client Anonymization:** Anonymize all client names listed in `reference/client_blocklist.txt` (using sector/scale descriptors while preserving verified metrics), unless the user explicitly instructs otherwise for a specific application.
- **References Section (CV):** Must read exactly `Professional references available upon request.` unless the JD explicitly mandates named referees (in which case flag it in the daily briefing for user input).
- **Human-Like (Non-AI) Prose:** Write in crisp, natural, executive English. Vary sentence length, use concrete verbs and verified numbers, and NEVER use AI clichés (*delve, tapestry, testament, spearheaded synergies, seasoned professional, cutting-edge, game-changer, holistic approach, results-driven professional, dynamic professional*). Avoid overuse of em-dashes.

## 5. Standard Execution Rules
- Always invoke Python using `.venv/bin/python` for workspace scripts requiring installed libraries.
- Never upload a `.docx` to Google Drive until `.venv/bin/python scripts/verify_docx.py` returns exit code `0`.
