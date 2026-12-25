# SPDX-License-Identifier: Apache-2.0
"""Rule-group loading and glob-scoped activation."""

from __future__ import annotations

import fnmatch
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_rule_groups(rules_dir=None) -> dict:
    """Load rule groups keyed by group id, each with applies_to globs."""
    rules_dir = pathlib.Path(rules_dir or ROOT / "rules")
    groups = {}
    for path in sorted(rules_dir.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        group_id = data.get("group") or data.get("id") or path.stem
        applies_to = data.get("applies_to") or []
        if not isinstance(applies_to, list) or not applies_to:
            raise ValueError(f"{path.name}: applies_to must be a non-empty glob list")
        groups[group_id] = {
            "path": path,
            "applies_to": list(applies_to),
            "rules": data.get("rules") or data.get("controls") or [],
        }
    return groups


def _matches(relpath: str, pattern: str) -> bool:
    if fnmatch.fnmatch(relpath, pattern):
        return True
    # fnmatch has no globstar: **/*.c must also match a top-level a.c
    if pattern.startswith("**/") and fnmatch.fnmatch(relpath, pattern[3:]):
        return True
    return False


def matching_groups(relpath, groups=None) -> list:
    """Return rule-group ids whose applies_to globs match a repo-relative path."""
    groups = groups if groups is not None else load_rule_groups()
    rel = str(relpath).replace("\\", "/")
    return sorted(gid for gid, group in groups.items()
                  if any(_matches(rel, pat) for pat in group["applies_to"]))
