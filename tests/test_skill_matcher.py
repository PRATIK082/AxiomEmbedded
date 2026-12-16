# SPDX-License-Identifier: Apache-2.0
"""Tests for the skill keyword matcher and its generated registry."""
from __future__ import annotations

import pathlib
import subprocess
import sys

from packages.skills.matcher import build_index, match, score

ROOT = pathlib.Path(__file__).resolve().parents[1]

CATALOG = {
    "skills": [
        {
            "id": "axiom-can-stack-integration",
            "path": "skills/axiom-can-stack-integration",
            "tags": ["can", "automotive"],
            "category": "can",
            "subdomain": "stack",
        },
        {
            "id": "axiom-zephyr-driver",
            "path": "skills/axiom-zephyr-driver",
            "tags": ["zephyr", "driver"],
            "category": "driver",
            "subdomain": "rtos",
        },
    ]
}


def test_keywords_drop_prefix_and_stopwords():
    index = build_index(CATALOG)
    entry = index["skills"][0]
    assert "can" in entry["keywords"]
    assert "stack" in entry["keywords"]
    assert all("axiom" not in keyword for keyword in entry["keywords"])


def test_match_ranks_relevant_skill_first():
    index = build_index(CATALOG)
    ranked = match("integrate a CAN stack on the target board", index)
    assert ranked[0]["id"] == "axiom-can-stack-integration"
    assert {r["id"] for r in ranked} == {"axiom-can-stack-integration"}


def test_weight_scales_score_and_zero_hides_hub():
    weighted = {"skills": [dict(CATALOG["skills"][0], weight=2.0)]}
    hub = {"skills": [dict(CATALOG["skills"][0], weight=0.0)]}
    assert score("can stack", build_index(weighted)["skills"][0]) == \
        2 * score("can stack", build_index(CATALOG)["skills"][0])
    assert match("can stack", build_index(hub)) == []


def test_match_limit_and_empty_task():
    index = build_index(CATALOG)
    assert len(match("can zephyr driver stack", index, limit=1)) == 1
    assert match("", index) == []
    assert match("unrelated words here", index) == []


def test_generated_registry_is_current():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_skill_matcher.py"),
         "--check"],
        capture_output=True, text=True, cwd=ROOT,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
