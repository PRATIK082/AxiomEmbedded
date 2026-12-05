# SPDX-License-Identifier: Apache-2.0
"""Tests for the instruction-file audit."""

from packages.instructions_audit import scan


def test_scan_flags_bloat_duplication_and_dangling(tmp_path):
    shared = "Shared boilerplate sentence that is long enough to be detected as duplication."
    for index in range(3):
        skill = tmp_path / "skills" / f"s{index}"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            "\n".join(["line"] * 10) + "\n" + shared + "\n", encoding="utf-8")
    big = tmp_path / "skills" / "big"
    big.mkdir(parents=True)
    (big / "SKILL.md").write_text("\n".join(["x"] * 12), encoding="utf-8")
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "guide.md").write_text("See [missing](nope.md).\n", encoding="utf-8")

    report = scan(tmp_path, limits={"SKILL.md": 10}, dup_threshold=3)

    assert any(item["path"].endswith("big/SKILL.md") for item in report["bloat"])
    assert report["duplicates"]
    assert report["dangling"] == [{"path": "docs/guide.md", "target": "nope.md"}]
