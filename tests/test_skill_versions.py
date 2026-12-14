from __future__ import annotations

import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "bump_skill_versions", ROOT / "scripts" / "bump_skill_versions.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

FRONTMATTER = "---\nname: {name}\nversion: {version}\n---\n# {name}\n"


def make_skill(root: pathlib.Path, name: str, version: str = "1.0.0") -> pathlib.Path:
    directory = root / "skills" / name
    (directory / "references").mkdir(parents=True)
    (directory / "SKILL.md").write_text(
        FRONTMATTER.format(name=name, version=version), encoding="utf-8"
    )
    return directory


def test_bump_increments_patch_only() -> None:
    text = FRONTMATTER.format(name="demo", version="1.2.9")
    new, old = MOD.bump_frontmatter(text)
    assert old == "1.2.9"
    assert "version: 1.2.10" in new
    assert new.count("version:") == 1


def test_bump_preserves_crlf() -> None:
    text = "---\r\nname: demo\r\nversion: 0.1.0\r\n---\r\n# demo\r\n"
    new, old = MOD.bump_frontmatter(text)
    assert old == "0.1.0"
    assert "version: 0.1.1\r\n" in new
    assert "\n" not in new.replace("\r\n", "")


def test_bump_rejects_malformed_semver() -> None:
    text = FRONTMATTER.format(name="demo", version="1.0")
    with pytest.raises(ValueError):
        MOD.bump_frontmatter(text)


def test_bump_without_frontmatter_is_noop() -> None:
    text = "# no frontmatter\nversion: 1.0.0\n"
    new, old = MOD.bump_frontmatter(text)
    assert (new, old) == (text, None)


def test_owning_skill_maps_nested_files_and_ignores_outside(tmp_path: pathlib.Path) -> None:
    directory = make_skill(tmp_path, "demo")
    nested = directory / "references" / "notes.md"
    nested.write_text("notes", encoding="utf-8")
    assert MOD.owning_skill("skills/demo/references/notes.md", tmp_path) == directory
    assert MOD.owning_skill("README.md", tmp_path) is None


def test_plan_bumps_each_skill_once(tmp_path: pathlib.Path) -> None:
    make_skill(tmp_path, "demo", version="1.0.0")
    make_skill(tmp_path, "other", version="2.3.4")
    other = tmp_path / "skills" / "other"
    paths = [
        "skills/demo/SKILL.md",
        "skills/demo/references/notes.md",
        "skills/other/scripts/check.py",
        "docs/outside.md",
    ]
    (other / "scripts").mkdir()
    results = MOD.plan(paths, tmp_path, apply=True)
    names = sorted(r["skill"] for r in results)
    assert names == ["demo", "other"]
    demo_text = (tmp_path / "skills" / "demo" / "SKILL.md").read_text(encoding="utf-8")
    other_text = (other / "SKILL.md").read_text(encoding="utf-8")
    assert "version: 1.0.1" in demo_text
    assert "version: 2.3.5" in other_text
