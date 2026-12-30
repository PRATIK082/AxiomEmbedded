"""Tests for axiom-hardware-security validation and matrix scripts."""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


hws_validate = _load("hws_validate_mod", ROOT / "scripts" / "validate.py")
hws_matrix = _load("hws_matrix_mod", ROOT / "scripts" / "check_assessment_matrix.py")


def _matrix():
    return yaml.safe_load(
        (ROOT / "templates" / "test-matrix.template.yaml").read_text(encoding="utf-8")
    )


def test_template_matrix_is_valid():
    assert hws_matrix.check_matrix(_matrix()) == []


def test_markdown_templates_validate():
    for name in (
        "device-assessment-plan.template.md",
        "finding-report.template.md",
        "hsm-readiness-review.template.md",
    ):
        errors = hws_validate.validate(ROOT / "templates" / name)
        assert errors == [], f"{name}: {errors}"


def test_validate_missing_file(tmp_path):
    assert hws_validate.validate(tmp_path / "missing.md")


def test_validate_detects_missing_section(tmp_path):
    src = (ROOT / "templates" / "finding-report.template.md").read_text(encoding="utf-8")
    p = tmp_path / "report.md"
    p.write_text(src.replace("## Methodology", "## Other"), encoding="utf-8")
    assert any("Methodology" in e for e in hws_validate.validate(p))


def test_validate_detects_todo(tmp_path):
    src = (ROOT / "templates" / "finding-report.template.md").read_text(encoding="utf-8")
    p = tmp_path / "report.md"
    p.write_text(src + "\nTODO\n", encoding="utf-8")
    assert any("TODO" in e for e in hws_validate.validate(p))


def test_validate_detects_missing_authorization(tmp_path):
    src = (ROOT / "templates" / "finding-report.template.md").read_text(encoding="utf-8")
    p = tmp_path / "report.md"
    p.write_text(src.replace("Authorized by:", "Approved:"), encoding="utf-8")
    assert any("Authorized by:" in e for e in hws_validate.validate(p))


def test_validate_detects_missing_rework_authorization(tmp_path):
    src = (ROOT / "templates" / "finding-report.template.md").read_text(encoding="utf-8")
    p = tmp_path / "report.md"
    p.write_text(src.replace("Rework authorization:", "Rework:"), encoding="utf-8")
    assert any("Rework authorization:" in e for e in hws_validate.validate(p))


def test_validate_detects_missing_standard(tmp_path):
    src = (ROOT / "templates" / "finding-report.template.md").read_text(encoding="utf-8")
    p = tmp_path / "report.md"
    p.write_text(src.replace("NIST SP 800-115", "NIST guidance"), encoding="utf-8")
    assert any("NIST SP 800-115" in e for e in hws_validate.validate(p))


def test_matrix_missing_authorization():
    m = _matrix()
    del m["engagement"]["authorization"]
    assert any("authorization" in e for e in hws_matrix.check_matrix(m))


def test_matrix_missing_rework_authorization():
    m = _matrix()
    del m["engagement"]["rework_authorization"]
    assert any("rework_authorization" in e for e in hws_matrix.check_matrix(m))


def test_matrix_missing_category():
    m = _matrix()
    m["cases"] = [c for c in m["cases"] if c["category"] != "side-channel"]
    assert any("side-channel" in e for e in hws_matrix.check_matrix(m))


def test_matrix_duplicate_id():
    m = _matrix()
    m["cases"][1]["id"] = m["cases"][0]["id"]
    assert any("duplicate" in e.lower() for e in hws_matrix.check_matrix(m))


def test_matrix_rejects_field_safety_level():
    for level in ("live", "production"):
        m = _matrix()
        m["cases"][0]["safety_level"] = level
        assert any("safety_level" in e for e in hws_matrix.check_matrix(m))


def test_matrix_missing_negative_case():
    m = _matrix()
    m["cases"] = [c for c in m["cases"] if c["category"] != "ota-update" or c["case_type"] == "positive"]
    assert any("ota-update" in e and "negative" in e for e in hws_matrix.check_matrix(m))


def test_matrix_missing_detection_mapping():
    m = _matrix()
    del m["cases"][0]["detection_mapping"]
    assert any("detection_mapping" in e for e in hws_matrix.check_matrix(m))


def test_matrix_destructive_requires_authorization():
    m = _matrix()
    m["cases"][3]["destructive"] = True
    assert any("destructive" in e for e in hws_matrix.check_matrix(m))


def test_matrix_destructive_flag_must_be_bool():
    m = _matrix()
    m["cases"][3]["destructive"] = "yes"
    assert any("destructive" in e for e in hws_matrix.check_matrix(m))


def test_evals_json_has_scenarios():
    data = json.loads((ROOT / "tests" / "evals.json").read_text(encoding="utf-8"))
    assert len(data["evals"]) >= 6
    for item in data["evals"]:
        assert item["expected_behavior"]
