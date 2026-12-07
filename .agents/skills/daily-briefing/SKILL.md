---
name: daily-briefing
description: Compiles today's EAT SQLite ledger into a clean HTML Gmail digest split into Category 1 (Strong Fit, Moderate Fit, Manual Fetch) and Category 2 (Consulting & AI Training), sends it via Gmail MCP, and pushes data/tracker.db to main.
---

# Daily Briefing Workflow

1. **Pull Today's Opportunities (EAT Date):**
   - Run `TZ=Africa/Nairobi .venv/bin/python scripts/tracker.py summary`.

2. **Compile Clean HTML Briefing (Omit `low` Fit Completely):**
   Organize into four clearly labeled sections:
   - **Category 1A — Strong Fit (Tailored Word Docs Ready on Google Drive):**
     - Role Title, Organization (and Recruiter if applicable), Fit Score, Job Link, **Google Drive Folder Link**, whether a Cover Letter was generated, and any action warnings (`[Verify Recruiter Address]`, named referees required, or validation flags).
   - **Category 1B — Moderate Fit (Review & Gap Mitigation Needed):**
     - Role Title, Organization, Fit Score, Job Link, Matched Strengths, Identified Gaps, and Mitigation Questions. Include a 1-line reminder that the user can paste extra evidence in Antigravity to trigger tailored documents.
   - **Category 1C — Manual JD Fetch Needed (Authwalled Alerts):**
     - Role Title, Organization, and direct alert link so the user can fetch and paste the JD if interested.
   - **Category 2 — Consulting & AI Training Opportunities (Alerts Only — No CV/Cover Letter):**
     - Platform (Micro1, Turing, OpenTrain, etc.), Role/Project Title, direct link, and 1–2 line relevance summary.

3. **Zero-Matches Confirmation:**
   - If zero qualifying items appear across all four sections today, still send a brief 3-line *"Daily Job Briefing — No New Matches Today"* email confirming the 9:00 AM EAT scan ran cleanly (include count of Gmail alerts checked and Low Fit items filtered out).

4. **Send Briefing via Gmail MCP:**
   - Send to the user's own Gmail address with subject:
     `Daily Job Briefing (YYYY-MM-DD) — <X> Strong | <Y> Moderate | <Z> Consulting/AI`

5. **Persist Deduplication Ledger to GitHub (Remote Project Rule):**
   - Check `git status` for `data/tracker.db`.
   - If modified, stage ONLY `data/tracker.db`, commit with message `chore(tracker): update ledger for YYYY-MM-DD`, and push to `main` so future remote runs remember every processed opportunity.
