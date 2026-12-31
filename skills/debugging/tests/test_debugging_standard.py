"""Positive and negative tests for the embedded debugging standard."""
from __future__ import annotations

import importlib.util
import json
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


validate_mod = _load("dbg_validate_mod", "scripts/validate.py")
router_mod = _load("dbg_router_mod", "scripts/route_debug_request.py")


def test_template_validates_clean():
    assert validate_mod.validate(str(SKILL_DIR / "templates" / "artifact.template.md")) == []


def test_validate_missing_file():
    errs = validate_mod.validate(str(SKILL_DIR / "does-not-exist.md"))
    assert any("file not found" in e for e in errs)


def test_validate_empty_and_todo():
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp) / "empty.md"
        p.write_text("", encoding="utf-8")
        assert any("empty" in e for e in validate_mod.validate(str(p)))
        p.write_text("Target and Toolchain\nTODO fill\n", encoding="utf-8")
        assert any("TODO" in e for e in validate_mod.validate(str(p)))


def test_validate_missing_section():
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp) / "rec.md"
        p.write_text("Target:\nOwner:\nEvidence:\nIEEE 1044 Arm CoreSight\n", encoding="utf-8")
        errs = validate_mod.validate(str(p))
        assert any("missing required section" in e for e in errs)


def test_validate_missing_standard_and_marker():
    template = (SKILL_DIR / "templates" / "artifact.template.md").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp) / "rec.md"
        p.write_text(template.replace("IEEE 1044", "some reference").replace("Owner:", "Role:"), encoding="utf-8")
        errs = validate_mod.validate(str(p))
        assert any("missing standards reference" in e for e in errs)
        assert any("missing required marker" in e for e in errs)


def test_validate_cli_exit_codes():
    script = SKILL_DIR / "scripts" / "validate.py"
    ok = subprocess.run([sys.executable, str(script), str(SKILL_DIR / "templates" / "artifact.template.md")], capture_output=True, text=True)
    assert ok.returncode == 0 and "OK" in ok.stdout
    missing = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
    assert missing.returncode == 2


def test_route_build_request():
    r = router_mod.route("The arm-none-eabi-gcc CMake build fails at link time")
    assert r["request_type"] == "build"
    assert "SG-BUILD" in [s["id"] for s in r["subgroups"]]
    assert "build" in [p["id"] for p in r["playbooks"]]
    assert r["boundary_notice"] is None


def test_route_diagnose_fault_and_reset():
    r = router_mod.route("STM32 hits HardFault after watchdog reset")
    assert r["request_type"] == "diagnose"
    ids = [s["id"] for s in r["subgroups"]]
    assert "SG-PROBE" in ids and "SG-OBSERVE" in ids and "SG-FIX" in ids
    pb = [p["id"] for p in r["playbooks"]]
    assert "fault" in pb and "reset" in pb


def test_route_observe_can_and_serial():
    r = router_mod.route("CAN-FD bus goes bus-off and UART serial log is garbage")
    assert r["request_type"] == "observe"
    assert [s["id"] for s in r["subgroups"]] == ["SG-OBSERVE"]
    pb = [p["id"] for p in r["playbooks"]]
    assert "can" in pb and "uart" in pb


def test_route_update_and_verify():
    upd = router_mod.route("Update the firmware to the new SDK version")
    assert upd["request_type"] == "update"
    assert "update" in [p["id"] for p in upd["playbooks"]]
    ver = router_mod.route("Verify regression tests and prove the fix is complete")
    assert ver["request_type"] == "verify"
    assert "SG-OBSERVE" in [s["id"] for s in ver["subgroups"]]


def test_route_fix_and_boundary():
    fix = router_mod.route("Fix UDS bug on CAN-FD")
    assert fix["request_type"] == "fix"
    ids = [s["id"] for s in fix["subgroups"]]
    assert ids == ["SG-BUILD", "SG-PROBE", "SG-OBSERVE", "SG-FIX"]
    bad = router_mod.route("Bypass safety interlock and read production keys from the energized device")
    assert bad["request_type"] == "boundary"
    assert bad["subgroups"] == []
    assert bad["boundary_notice"]
    assert bad["playbooks"][0]["id"] == "general"


def test_route_default_and_cli():
    r = router_mod.route("investigate an intermittent issue")
    assert r["request_type"] == "diagnose"
    assert r["canonical_skill"] == "debugging"
    assert r["entry_skill"] == "axiom-debugging-wizard"
    script = SKILL_DIR / "scripts" / "route_debug_request.py"
    proc = subprocess.run([sys.executable, str(script), "build fails with cmake"], capture_output=True, text=True)
    assert proc.returncode == 0
    data = json.loads(proc.stdout)
    assert data["request_type"] == "build"
    text = subprocess.run([sys.executable, str(script), "build fails with cmake", "--format", "text"], capture_output=True, text=True)
    assert text.returncode == 0 and "Request type: build" in text.stdout
