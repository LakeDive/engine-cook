#!/usr/bin/env python3
"""Checks for the engine-cook skill: SKILL.md frontmatter and the files the skill refers to.

Run: python3 scripts/check.py (Python 3.10+, no dependencies). Exits 1 on any problem.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep:
            out[key.strip()] = value.strip()
    return out


def main() -> int:
    problems: list[str] = []
    skill = (ROOT / "SKILL.md").read_text()
    fm = frontmatter(skill)
    if fm.get("name") != "engine-cook":
        problems.append("SKILL.md: frontmatter name must be engine-cook")
    desc = fm.get("description", "")
    if not desc:
        problems.append("SKILL.md: frontmatter description is missing")
    elif len(desc) > 1024:
        problems.append(f"SKILL.md: description has {len(desc)} characters, at most 1024")

    docs = sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts)
    for doc in docs:
        text = doc.read_text()
        rel = doc.relative_to(ROOT)
        # paths the skill tells the agent to read: `references/...md`, `templates/...md`
        for ref in re.findall(r"`((?:references|templates)/[\w/.<>-]+?\.md)`", text):
            if "<" in ref:
                continue
            if not (ROOT / ref).exists():
                problems.append(f"{rel}: refers to {ref}, which does not exist")
        # relative Markdown links
        for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
            if re.match(r"[a-z]+:", target):
                continue
            if not (doc.parent / target).exists():
                problems.append(f"{rel}: link to {target}, which does not exist")
        if "\u2014" in text:
            problems.append(f"{rel}: contains an em dash")

    for p in problems:
        print(p)
    if problems:
        return 1
    print(f"ok: {len(docs)} files checked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
