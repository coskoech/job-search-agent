#!/usr/bin/env python3
"""SQLite opportunity ledger for deduplication and daily briefing compilation."""
from __future__ import annotations

import argparse
import json
import sqlite3
from datetime import date, datetime, timezone
from pathlib import Path

DB_PATH = Path("data/tracker.db")


def get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS opportunities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dedup_key TEXT UNIQUE NOT NULL,
                date_seen TEXT NOT NULL,
                category TEXT NOT NULL,
                organization TEXT NOT NULL,
                recruiter TEXT DEFAULT '',
                title TEXT NOT NULL,
                url TEXT DEFAULT '',
                fit_tier TEXT NOT NULL,
                fit_score INTEGER DEFAULT 0,
                cover_letter_required INTEGER DEFAULT 0,
                drive_url TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
            """
        )
    print(json.dumps({"status": "initialized", "db": str(DB_PATH)}))


def normalize_key(key: str) -> str:
    return " ".join(key.strip().lower().split())


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init")

    p_exists = sub.add_parser("exists")
    p_exists.add_argument("--key", required=True)

    p_add = sub.add_parser("add")
    p_add.add_argument("--key", required=True)
    p_add.add_argument("--category", choices=["1", "2"], required=True)
    p_add.add_argument("--org", required=True)
    p_add.add_argument("--recruiter", default="")
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--url", default="")
    p_add.add_argument(
        "--fit-tier",
        choices=["strong", "moderate", "low", "manual", "cat2"],
        required=True,
    )
    p_add.add_argument("--score", type=int, default=0)
    p_add.add_argument("--cover-letter-required", action="store_true")
    p_add.add_argument("--drive-url", default="")
    p_add.add_argument("--notes", default="")
    p_add.add_argument("--date", default=date.today().isoformat())

    p_upd = sub.add_parser("update")
    p_upd.add_argument("--key", required=True)
    p_upd.add_argument("--fit-tier")
    p_upd.add_argument("--score", type=int)
    p_upd.add_argument("--drive-url")
    p_upd.add_argument("--notes")

    p_sum = sub.add_parser("summary")
    p_sum.add_argument("--date", default=date.today().isoformat())

    args = parser.parse_args()

    if args.cmd == "init":
        init_db()
        return

    with get_conn() as conn:
        if args.cmd == "exists":
            row = conn.execute(
                "SELECT id, fit_tier, date_seen FROM opportunities WHERE dedup_key = ?",
                (normalize_key(args.key),),
            ).fetchone()
            print(json.dumps({"exists": row is not None, "record": dict(row) if row else None}))

        elif args.cmd == "add":
            now = datetime.now(timezone.utc).isoformat()
            conn.execute(
                """
                INSERT OR IGNORE INTO opportunities
                (dedup_key, date_seen, category, organization, recruiter, title, url,
                 fit_tier, fit_score, cover_letter_required, drive_url, notes, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    normalize_key(args.key),
                    args.date,
                    args.category,
                    args.org.strip(),
                    args.recruiter.strip(),
                    args.title.strip(),
                    args.url.strip(),
                    args.fit_tier,
                    args.score,
                    1 if args.cover_letter_required else 0,
                    args.drive_url.strip(),
                    args.notes.strip(),
                    now,
                ),
            )
            print(json.dumps({"status": "added", "key": normalize_key(args.key)}))

        elif args.cmd == "update":
            fields, vals = [], []
            if args.fit_tier is not None:
                fields.append("fit_tier = ?")
                vals.append(args.fit_tier)
            if args.score is not None:
                fields.append("fit_score = ?")
                vals.append(args.score)
            if args.drive_url is not None:
                fields.append("drive_url = ?")
                vals.append(args.drive_url.strip())
            if args.notes is not None:
                fields.append("notes = ?")
                vals.append(args.notes.strip())
            if fields:
                vals.append(normalize_key(args.key))
                conn.execute(
                    f"UPDATE opportunities SET {', '.join(fields)} WHERE dedup_key = ?",
                    vals,
                )
            print(json.dumps({"status": "updated", "key": normalize_key(args.key)}))

        elif args.cmd == "summary":
            rows = conn.execute(
                "SELECT * FROM opportunities WHERE date_seen = ? ORDER BY category, fit_score DESC",
                (args.date,),
            ).fetchall()
            print(json.dumps([dict(r) for r in rows], indent=2))


if __name__ == "__main__":
    main()
