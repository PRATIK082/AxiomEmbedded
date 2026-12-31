"""Positive and negative tests for the debugging wizard routing artifact."""
from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys
import tempfile

SKILL_DIR = pathlib.Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, SKILL_DIR / rel)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


validate_mod = _load("wizard_validate_mod", "scripts/validate.py")


def test_template_validates_clean():
    assert validate_mod.validate(str(SKILL_DIR / "templates" / "artifact.template.md")) == []


def test_validate_missing_file():
    errs = validate_mod.validate(str(SKILL_DIR / "missing.md"))
    assert any("file not found" in e for e in errs)


def test_validate_empty_and_todo():
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp) / "artifact.md"
        p.write_text("", encoding="utf-8")
        assert any("empty" in e for e in validate_mod.validate(str(p)))
        p.write_text("Target:\nTODO fill\n", encoding="utf-8")
        assert any("TODO" in e for e in validate_mod.validate(str(p)))


def test_validate_missing_section():
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp) / "artifact.md"
        p.write_text("Target:\nOwner:\nEvidence:\nIEEE 1044 Arm CoreSight\n", encoding="utf-8")
        errs = validate_mod.validate(str(p))
        assert any("missing required section" in e for e in errs)


def test_validate_missing_standard_and_marker():
    template = (SKILL_DIR / "templates" / "artifact.template.md").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp) / "artifact.md"
        p.write_text(template.replace("Arm CoreSight", "other trace").replace("Target:", "Device:"), encoding="utf-8")
        errs = validate_mod.validate(str(p))
        assert any("missing standards reference" in e for e in errs)
        assert any("missing required marker" in e for e in errs)


def test_validate_cli_exit_codes():
    script = SKILL_DIR / "scripts" / "validate.py"
    ok = subprocess.run([sys.executable, str(script), str(SKILL_DIR / "templates" / "artifact.template.md")], capture_output=True, text=True)
    assert ok.returncode == 0 and "OK" in ok.stdout
    missing = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
    assert missing.returncode == 2
