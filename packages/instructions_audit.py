# SPDX-License-Identifier: Apache-2.0
"""Audit instruction files for bloat, duplication and dangling references."""

from __future__ import annotations

import collections
import pathlib
import re

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
SKIP_PREFIX = ("http://", "https://", "mailto:", "#", "tel:")
DEFAULT_LIMITS = {"SKILL.md": 500, "AGENT.md": 400, "AGENTS.md": 600}
DOC_PATTERNS = (
    "AGENTS.md",
    "README.md",
    "docs/**/*.md",
    "skills/**/SKILL.md",
    "agents/**/AGENT.md",
    "workflows/**/*.md",
    "rules/**/*.yaml",
)


def instruction_files(root) -> list:
    """Return sorted instruction files under root."""
    root = pathlib.Path(root)
    found = []
    for pattern in DOC_PATTERNS:
        found.extend(p for p in root.glob(pattern) if p.is_file())
    return sorted(set(found))


def scan(root, *, limits=None, dup_threshold=20, min_dup_len=60) -> dict:
    """Scan instruction files.

    Returns bloat (file over its line limit), duplicates (non-trivial lines
    repeated across many files) and dangling relative markdown links.
    """
    root = pathlib.Path(root)
    limits = {**DEFAULT_LIMITS, **(limits or {})}
    files = instruction_files(root)
    bloat = []
    seen = collections.defaultdict(set)
    texts = {}
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        texts[path] = text
        rel = path.relative_to(root).as_posix()
        lines = text.splitlines()
        limit = limits.get(path.name, 1000)
        if len(lines) > limit:
            bloat.append({"path": rel, "lines": len(lines), "limit": limit})
        for line in lines:
            stripped = line.strip()
            if len(stripped) >= min_dup_len and not stripped.startswith(("http://", "https://")):
                seen[stripped].add(rel)
    duplicates = [
        {"count": len(where), "files": sorted(where)[:5], "text": line[:120]}
        for line, where in seen.items() if len(where) >= dup_threshold
    ]
    duplicates.sort(key=lambda item: (-item["count"], item["text"]))
    dangling = []
    for path, text in texts.items():
        rel = path.relative_to(root).as_posix()
        for match in LINK_RE.finditer(text):
            target = match.group(1)
            if target.startswith(SKIP_PREFIX) or "://" in target or "<" in target or "{" in target:
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            resolved = (path.parent / target).resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                continue
            if not resolved.exists():
                dangling.append({"path": rel, "target": target})
    return {"files": len(files), "bloat": bloat, "duplicates": duplicates,
            "dangling": dangling}
