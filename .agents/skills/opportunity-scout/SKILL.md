---
name: opportunity-scout
description: Daily scouting workflow with two parallel tracks — Category 1 (Gmail Job-Alerts -> public JD resolution) and Category 2 (Micro1, Turing, OpenTrain & domain-matched consulting/AI-training boards) — deduplicated via scripts/tracker.py.
---

# Opportunity Scout Workflow

Read `reference/candidate_profile.json` first to understand the candidate's target domains, languages, and Category 2 niches. Run Track A and Track B in parallel.

## Track A: Category 1 (Employment Opportunities from Gmail)
1. Use the **Gmail MCP** server to search for unread messages matching `label:Job-Alerts newer_than:2d`.
2. Parse every alert email and extract each listed opportunity: `title`, `organization`, `recruiter` (if a third-party search firm or agency is named), and `link`.
3. For each extracted item:
   - Build a stable dedup key: `<organization>::<title>`.
   - Run `TZ=Africa/Nairobi .venv/bin/python scripts/tracker.py exists --key "<key>"`. If `exists` is `true`, skip immediately.
   - **Resolve the Full JD:**
     - Fetch the public listing URL via HTTP (`httpx`) or public browser read.
     - If the URL hits a LinkedIn login wall or authwall, do NOT log in. Instead, run a web search for `"<Organization>" "<Exact Title>"` (plus `"<Recruiter>"` if named) to find the public JD on the employer's or recruiter's own careers portal.
     - **If full JD is resolved:** Hand off the full JD text, source URL, organization, recruiter name (if any), and whether a cover letter is required/requested to the `fit-evaluator` skill.
     - **If trapped behind an authwall with no public mirror:** Log via:
       `TZ=Africa/Nairobi .venv/bin/python scripts/tracker.py add --key "<key>" --category 1 --org "<org>" --recruiter "<recruiter>" --title "<title>" --url "<url>" --fit-tier manual --score 0 --notes "Authwalled JD; manual fetch required."`
4. Mark processed `Job-Alerts` emails as read in Gmail ONLY after every item extracted from them has been logged in `data/tracker.db`.

## Track B: Category 2 (Consulting & AI Training Platforms)
1. Scout live public openings on **Micro1**, **Turing**, **OpenTrain**, and up to 2–3 additional reputable consulting/AI-training boards aligned with `category2_niches` and `languages` in `reference/candidate_profile.json`.
2. For each relevant live opening:
   - Check deduplication via `TZ=Africa/Nairobi .venv/bin/python scripts/tracker.py exists --key "<platform>::<title>"`.
   - If new and aligned with `candidate_profile.json`, log via:
     `TZ=Africa/Nairobi .venv/bin/python scripts/tracker.py add --key "<platform>::<title>" --category 2 --org "<platform>" --title "<title>" --url "<url>" --fit-tier cat2 --score 0 --notes "<2-sentence relevance summary + pay/rate if public>"`
   - NEVER generate a CV or cover letter for Category 2 opportunities.
