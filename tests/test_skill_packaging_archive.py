from __future__ import annotations

import importlib.util
import pathlib
import zipfile

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "package_skill", ROOT / "scripts" / "package_skill.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def make_skill(root: pathlib.Path) -> pathlib.Path:
    skill = root / "skills" / "demo"
    (skill / "references").mkdir(parents=True)
    (skill / "scripts").mkdir()
    (skill / "tests").mkdir()
    (skill / "__pycache__").mkdir()
    (skill / "SKILL.md").write_text("---\nname: demo\n---\n# demo\n", encoding="utf-8")
    (skill / "references" / "notes.md").write_text("a\r\nb\r\n", encoding="utf-8", newline="")
    (skill / "scripts" / "check.py").write_text("print('ok')\n", encoding="utf-8")
    (skill / "tests" / "test_demo.py").write_text("def test(): pass\n", encoding="utf-8")
    (skill / "__pycache__" / "x.pyc").write_bytes(b"\0")
    return skill


def test_payload_excludes_tests_and_cache(tmp_path: pathlib.Path) -> None:
    skill = make_skill(tmp_path)
    names = [p.relative_to(skill).as_posix() for p in MOD.payload_files(skill)]
    assert names == ["SKILL.md", "references/notes.md", "scripts/check.py"]


def test_archive_is_deterministic_and_normalized(tmp_path: pathlib.Path) -> None:
    skill = make_skill(tmp_path)
    first = MOD.build(skill, tmp_path / "out" / "demo.skill")
    second = MOD.build(skill, tmp_path / "out2" / "demo.skill")
    assert first["sha256"] == second["sha256"]
    with zipfile.ZipFile(first["archive"]) as archive:
        infos = archive.infolist()
        assert [i.filename for i in infos] == [
            "demo/SKILL.md",
            "demo/references/notes.md",
            "demo/scripts/check.py",
        ]
        assert all(i.date_time == MOD.FIXED_DATE for i in infos)
        assert all((i.external_attr >> 16) == MOD.FIXED_MODE for i in infos)
        assert archive.read("demo/references/notes.md") == b"a\nb\n"


def test_build_rejects_missing_skill(tmp_path: pathlib.Path) -> None:
    with pytest.raises(FileNotFoundError):
        MOD.build(tmp_path / "skills" / "missing", tmp_path / "x.skill")
