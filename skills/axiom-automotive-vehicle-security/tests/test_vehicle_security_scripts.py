"""Tests for the axiom-automotive-vehicle-security helper scripts."""
from __future__ import annotations

import copy
import importlib.util
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load_module(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


validate = _load_module("avs_validate_mod", ROOT / "scripts" / "validate.py")
matrix_mod = _load_module("avs_matrix_mod", ROOT / "scripts" / "check_test_matrix.py")


def _base_matrix() -> dict:
    return yaml.safe_load((ROOT / "templates" / "test-matrix.template.yaml").read_text(encoding="utf-8"))


def test_template_matrix_is_valid():
    errs = matrix_mod.check_matrix(_base_matrix())
    assert errs == [], errs


def test_template_markdown_artifacts_validate():
    md_files = sorted((ROOT / "templates").glob("*.md"))
    assert md_files
    for md in md_files:
        errs = validate.validate(str(md))
        assert errs == [], f"{md.name}: {errs}"


def test_validate_rejects_missing_section(tmp_path):
    md = (ROOT / "templates" / "finding-report.template.md").read_text(encoding="utf-8")
    md = md.replace("## Methodology", "## Notes")
    p = tmp_path / "missing.md"
    p.write_text(md, encoding="utf-8")
    errs = validate.validate(str(p))
    assert any("Methodology" in e for e in errs), errs


def test_validate_rejects_todo_marker(tmp_path):
    md = (ROOT / "templates" / "assessment-plan.template.md").read_text(encoding="utf-8")
    p = tmp_path / "todo.md"
    p.write_text(md + "\nTODO: fill finding\n", encoding="utf-8")
    assert any("TODO" in e for e in validate.validate(str(p)))


def test_validate_rejects_missing_authorization_marker(tmp_path):
    md = (ROOT / "templates" / "finding-report.template.md").read_text(encoding="utf-8")
    md = md.replace("Authorized by:", "Approved:")
    p = tmp_path / "noauth.md"
    p.write_text(md, encoding="utf-8")
    assert any("Authorized by:" in e for e in validate.validate(str(p)))


def test_validate_rejects_missing_standard(tmp_path):
    md = (ROOT / "templates" / "finding-report.template.md").read_text(encoding="utf-8")
    md = md.replace("UNECE R155", "UNECE")
    p = tmp_path / "nostd.md"
    p.write_text(md, encoding="utf-8")
    assert any("UNECE R155" in e for e in validate.validate(str(p)))


def test_validate_missing_file():
    errs = validate.validate("does-not-exist-avs.md")
    assert errs and "not found" in errs[0]


def test_matrix_rejects_missing_authorization():
    spec = _base_matrix()
    spec["engagement"].pop("authorization")
    errs = matrix_mod.check_matrix(spec)
    assert any("engagement.authorization" in e for e in errs), errs


def test_matrix_rejects_missing_category():
    spec = _base_matrix()
    spec["cases"] = [c for c in spec["cases"] if c["category"] != "gnss"]
    errs = matrix_mod.check_matrix(spec)
    assert any("gnss" in e for e in errs), errs


def test_matrix_rejects_duplicate_id():
    spec = _base_matrix()
    spec["cases"][1]["id"] = spec["cases"][0]["id"]
    errs = matrix_mod.check_matrix(spec)
    assert any("duplicate id" in e for e in errs), errs


def test_matrix_rejects_live_safety_level():
    spec = _base_matrix()
    spec["cases"][0]["safety_level"] = "live"
    errs = matrix_mod.check_matrix(spec)
    assert any("forbidden" in e for e in errs), errs


def test_matrix_rejects_missing_negative_case():
    spec = _base_matrix()
    spec["cases"] = [
        c for c in spec["cases"]
        if not (c["category"] == "ivi" and c["case_type"] == "negative")
    ]
    errs = matrix_mod.check_matrix(spec)
    assert any("ivi" in e and "negative" in e for e in errs), errs


def test_matrix_rejects_missing_detection_mapping():
    spec = _base_matrix()
    target = copy.deepcopy(spec["cases"][0])
    target["detection_mapping"] = ""
    spec["cases"][0] = target
    errs = matrix_mod.check_matrix(spec)
    assert any("detection_mapping" in e for e in errs), errs


def test_matrix_rejects_destructive_without_authorization():
    spec = _base_matrix()
    spec["cases"][0]["destructive"] = True
    errs = matrix_mod.check_matrix(spec)
    assert any("destructive_authorized" in e for e in errs), errs
