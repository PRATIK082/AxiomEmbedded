# SPDX-License-Identifier: Apache-2.0
"""Keyword matcher index for skill discovery.

Matcher metadata is derived from the single source of truth
(``skills/catalog.yaml``) instead of a per-skill sidecar file: tags, id and
title tokens, category and subdomain become keywords, and each skill carries
a weight so hub skills such as the navigation index can be kept out of
results without touching the agent-facing description.

The agent-facing trigger text stays in SKILL.md frontmatter; this module only
feeds the generated ``registries/skill-matcher.json``.
"""
from __future__ import annotations

import re

SCHEMA_VERSION = 1
_STOP = {"axiom", "and", "the", "for", "with", "of", "to", "in", "on"}


def _tokens(text: str) -> list[str]:
    """Lowercase alphanumeric tokens, dropping stopwords and 1-char noise."""
    parts = re.split(r"[^a-z0-9]+", str(text).lower())
    return [p for p in parts if len(p) > 1 and p not in _STOP]


def _keywords(entry: dict) -> list[str]:
    """Collect matchable keywords for one catalog entry."""
    keywords: set[str] = set()
    for tag in entry.get("tags") or []:
        tag_text = str(tag).strip().lower()
        if tag_text:
            keywords.add(tag_text)
    for field in ("id", "title", "category", "subdomain"):
        value = entry.get(field)
        if value:
            keywords.update(_tokens(value))
    return sorted(keywords)


def build_index(catalog: dict) -> dict:
    """Build the matcher index from a parsed catalog mapping."""
    skills = [
        {
            "id": entry["id"],
            "path": entry.get("path"),
            "weight": float(entry.get("weight", 1.0)),
            "keywords": _keywords(entry),
        }
        for entry in catalog.get("skills", [])
    ]
    skills.sort(key=lambda s: s["id"])
    return {"schema_version": SCHEMA_VERSION, "skills": skills}


def score(task: str, entry: dict) -> float:
    """Score one task string against one index entry.

    A keyword counts when every token of the keyword appears in the task.
    Multi-word keywords therefore need all their words, and the entry weight
    scales the total (weight 0 keeps hub skills out of results).
    """
    task_tokens = set(_tokens(task))
    if not task_tokens:
        return 0.0
    hits = 0
    for keyword in entry.get("keywords", []):
        keyword_tokens = _tokens(keyword)
        if keyword_tokens and set(keyword_tokens) <= task_tokens:
            hits += 1
    return hits * float(entry.get("weight", 1.0))


def match(task: str, index: dict, limit: int = 5) -> list[dict]:
    """Return the top-scoring entries for a task, best first."""
    ranked = [
        {"id": entry["id"], "score": value}
        for entry in index.get("skills", [])
        if (value := score(task, entry)) > 0
    ]
    ranked.sort(key=lambda r: (-r["score"], r["id"]))
    return ranked[:limit]
