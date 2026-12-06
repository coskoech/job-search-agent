#!/usr/bin/env python3
"""Lock or unlock reference/ and templates/ with OS read-only bits + .LOCKED sentinel."""
from __future__ import annotations

import argparse
import os
import stat
from pathlib import Path

DIRS = [Path("reference"), Path("templates")]


def set_lock(target_dir: Path, lock: bool) -> None:
    if not target_dir.exists():
        print(f"Skipping missing directory: {target_dir}")
        return

    sentinel = target_dir / ".LOCKED"
    if not lock:
        if sentinel.exists():
            os.chmod(sentinel, stat.S_IRUSR | stat.S_IWUSR)
            sentinel.unlink()
        for item in target_dir.rglob("*"):
            if item.is_file():
                os.chmod(item, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
        print(f"UNLOCKED: {target_dir}/")
    else:
        for item in target_dir.rglob("*"):
            if item.is_file() and item.name != ".LOCKED":
                os.chmod(item, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
        sentinel.write_text("LOCKED: Do not modify files in this directory.\n", encoding="utf-8")
        os.chmod(sentinel, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
        print(f"LOCKED (read-only + hook guard active): {target_dir}/")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--unlock", action="store_true", help="Unlock folders for manual CV update")
    args = parser.parse_args()
    for d in DIRS:
        set_lock(d, lock=not args.unlock)


if __name__ == "__main__":
    main()
