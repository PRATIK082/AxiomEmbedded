# SPDX-License-Identifier: Apache-2.0
"""Tests for glob-scoped rule activation."""

from packages import rules


def test_every_rule_group_declares_globs():
    groups = rules.load_rule_groups()
    assert len(groups) >= 13
    for gid, group in groups.items():
        assert group["applies_to"], gid


def test_glob_matching_selects_language_groups():
    assert "c" in rules.matching_groups("src/main.c")
    assert "c" not in rules.matching_groups("src/main.cpp")
    assert "cpp" in rules.matching_groups("src/main.cpp")
    assert "c" in rules.matching_groups("main.h")


def test_glob_matching_selects_skill_groups():
    assert "skill-quality" in rules.matching_groups("skills/demo/SKILL.md")
    assert "testing" in rules.matching_groups("tests/test_rules.py")
    assert "skill-quality" not in rules.matching_groups("packages/rules.py")
