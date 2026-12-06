#!/usr/bin/env python3
"""PreToolUse hook guard protecting locked reference/, templates/, and hook files."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path.cwd().resolve()
REF_LOCK = ROOT / "reference" / ".LOCKED"
TPL_LOCK = ROOT / "templates" / ".LOCKED"

WRITE_TOOLS = {
    "write_file",
    "edit_file",
    "replace_file_content",
    "multi_replace_file_content",
    "delete_file",
}

SHELL_TOOLS = {"run_command", "bash", "terminal"}

MUTATING_SHELL_PATTERNS = [
    r"(^|\s)(rm|mv|unlink|truncate|chmod|chown|touch)\s",
    r"(^|\s)sed\s+.*-i",
    r"(^|\s)tee\s",
    r">>",
    r"(?<![0-9])>(?!=)",
    r"--unlock",
    r"open\s*\([^)]*['\"][wax+]",
    r"write_text|write_bytes|shutil\.(copy|move|rmtree)",
]


def protected_prefixes() -> list[str]:
    prefixes: list[str] = []
    if REF_LOCK.exists():
        prefixes.extend([
            "reference/",
            "reference\\",
            ".agents/hooks.json",
            "scripts/guard_readonly.py",
            "scripts/lock_reference.py",
        ])
    if TPL_LOCK.exists():
        prefixes.extend(["templates/", "templates\\"])
    return prefixes


def deny(reason: str) -> None:
    sys.stderr.write(f"BLOCKED BY READ-ONLY GUARD: {reason}\n")
    sys.exit(2)


def touches_protected(text: str, prefixes: list[str]) -> str | None:
    norm = text.replace("\\", "/")
    for p in prefixes:
        p_norm = p.replace("\\", "/").rstrip("/")
        if re.search(rf"(^|[\s'\"=/]){re.escape(p_norm)}(/|\b|$)", norm):
            return p_norm
    return None


def main() -> None:
    prefixes = protected_prefixes()
    if not prefixes:
        sys.exit(0)

    raw = sys.stdin.read().strip()
    if not raw:
        sys.exit(0)

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        sys.exit(0)

    tool_name = str(payload.get("tool_name", "")).lower()
    tool_input = payload.get("tool_input", {}) or {}
    serialized = tool_input if isinstance(tool_input, str) else json.dumps(tool_input)

    if tool_name in WRITE_TOOLS:
        hit = touches_protected(serialized, prefixes)
        if hit:
            deny(f"Tool '{tool_name}' cannot modify locked path '{hit}'.")
        sys.exit(0)

    if tool_name in SHELL_TOOLS:
        if isinstance(tool_input, dict):
            cmd = str(tool_input.get("command") or tool_input.get("cmd") or serialized)
        else:
            cmd = serialized
        hit = touches_protected(cmd, prefixes)
        if hit:
            for pat in MUTATING_SHELL_PATTERNS:
                if re.search(pat, cmd):
                    deny(
                        f"Shell command attempted to modify locked path '{hit}'. "
                        "Read-only access only."
                    )
        sys.exit(0)

    sys.exit(0)


if __name__ == "__main__":
    main()
