#!/usr/bin/env python3
"""Mechanical freshness check for agent docs.

Fails when a Markdown file links to a local path that doesn't exist, or when a
CLAUDE.md / AGENTS.md `@path` import points at a missing file. Stale pointers send
agents to dead ends, so this runs in CI. It deliberately doesn't judge prose:
factual claims get reviewed alongside the code change that affects them.

Usage: python3 scripts/check-docs.py [repo_root]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", ".scratch", ".venv", "venv"}
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
IMPORT_RE = re.compile(r"(?:^|\s)@([^\s`]+)")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
IMPORT_FILES = {"CLAUDE.md", "CLAUDE.local.md", "AGENTS.md"}


def markdown_files(root: Path):
    for path in root.rglob("*.md"):
        if not any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            yield path


def prose_lines(text: str):
    """Yield (line_no, line) outside fenced code blocks and HTML comments, inline code removed."""
    text = COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    in_fence = False
    for no, line in enumerate(text.splitlines(), 1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield no, INLINE_CODE_RE.sub("", line)


def is_local(target: str) -> bool:
    return not (
        target.startswith(("http://", "https://", "mailto:", "tel:", "#", "<"))
        or re.match(r"^[a-z][a-z0-9+.-]*:", target)
    )


def resolve(base: Path, target: str, root: Path) -> Path:
    target = target.split("#", 1)[0].split("?", 1)[0]
    if target.startswith("~/"):
        return Path(target).expanduser()
    if target.startswith("/"):
        return root / target.lstrip("/")
    return (base.parent / target).resolve()


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    errors: list[str] = []

    for md in markdown_files(root):
        rel = md.relative_to(root)
        for no, line in prose_lines(md.read_text(encoding="utf-8")):
            for target in LINK_RE.findall(line):
                if is_local(target) and target.split("#", 1)[0]:
                    if not resolve(md, target, root).exists():
                        errors.append(f"{rel}:{no}: broken link -> {target}")
            if md.name in IMPORT_FILES:
                for target in IMPORT_RE.findall(line):
                    if target.startswith("~/"):
                        continue  # personal imports live outside the repo
                    if not resolve(md, target, root).exists():
                        errors.append(f"{rel}:{no}: missing @import -> {target}")

    if errors:
        print("Doc freshness check failed:\n" + "\n".join(f"  {e}" for e in errors))
        return 1
    print("Doc freshness check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
