---
name: fit-evaluator
description: Evaluates resolved Category 1 JDs against reference/master_cv.md and reference/candidate_profile.json, routing roles to Strong Fit (auto-build), Moderate Fit (gap review), or Low Fit (silent log).
---

# Fit Evaluator Workflow

Read `reference/master_cv.md` and `reference/candidate_profile.json` directly before scoring. Never rely on memory alone.

## 1. Weighted Scoring Rubric (0–100)
Evaluate each resolved Category 1 JD across four dimensions:
- **Core Skills & Functional Match (40 pts):** Direct overlap with verified responsibilities and deliverables in `reference/master_cv.md`.
- **Seniority & Scope Alignment (25 pts):** Match in leadership level, team/budget scope, and years of experience.
- **Sector / Domain Relevance (20 pts):** Industry, market, or functional context alignment.
- **Eligibility & Practical Fit (15 pts):** Location/remote rules, language requirements, and mandatory degrees or certifications.

Check explicitly for **Hard Disqualifiers** (e.g., mandatory citizenship/work permit not held, required statutory license not held, or >2 seniority bands misaligned).

## 2. Tier Classification & Routing
- **Strong Fit (`score >= 80` AND zero hard disqualifiers):**
  - Log via `TZ=Africa/Nairobi .venv/bin/python scripts/tracker.py add ... --fit-tier strong --score <N>` (append `--cover-letter-required` if the JD requires or requests a cover letter).
  - Immediately hand off the full JD, recruiter/employer metadata, and fit summary to the **`document-tailor`** skill.
- **Moderate Fit (`score 60–79` OR `score >= 80` with 1–2 addressable gaps):**
  - Do NOT invoke `document-tailor`.
  - Write concise, structured notes containing:
    1. **Strengths:** 2–3 matched qualifications verified in `reference/master_cv.md`.
    2. **Identified Gaps:** Exact JD requirements missing or under-evidenced in `reference/master_cv.md`.
    3. **Mitigation Questions:** 2–3 direct questions asking the user what extra experience or evidence they can supply to close those gaps.
  - Log via `TZ=Africa/Nairobi .venv/bin/python scripts/tracker.py add ... --fit-tier moderate --score <N> --notes "<structured notes>"`.
- **Low Fit (`score < 60` OR hard disqualifier present):**
  - Log silently via `TZ=Africa/Nairobi .venv/bin/python scripts/tracker.py add ... --fit-tier low --score <N> --notes "<1-line reason>"`. Do not build artifacts or include in the daily email.
