# SPDX-License-Identifier: Apache-2.0
"""Deterministic tests for original embedded debugging helpers."""

from packages.debugger import (
    debug_tool_matrix,
    decode_fault_snapshot,
    parse_snapshot,
    plan_debug_request,
    preview_debug_session,
)


def test_plan_routes_build_request_and_includes_subgroups():
    res = plan_debug_request("cmake build fails with undefined reference on arm-none-eabi", toolchain="arm-none-eabi-gcc")
    assert res["status"] == "ok"
    assert res["request_type"] == "build"
    assert "build" in res["subgroups"]
    assert "fix" in res["subgroups"]
    assert "build" in res["playbooks"]
    assert res["canonical_skill"] == "debugging"
    assert res["entry_skill"] == "axiom-debugging-wizard"
    assert res["context"] == {"toolchain": "arm-none-eabi-gcc"}
    assert res["boundary_notice"] is None


def test_plan_routes_observe_diagnose_fix_verify_update_report_and_reproduce():
    assert plan_debug_request("capture UART serial log and CAN bus traffic")["request_type"] == "observe"
    diag = plan_debug_request("hardfault crash after watchdog reset, find root cause")
    assert diag["request_type"] == "diagnose"
    assert "fault" in diag["playbooks"] or "reset" in diag["playbooks"]
    assert plan_debug_request("fix the intermittent UART framing bug")["request_type"] == "fix"
    assert plan_debug_request("verify fix with regression test")["request_type"] == "verify"
    assert plan_debug_request("update firmware over OTA and verify rollback")["request_type"] == "update"
    assert plan_debug_request("write report with findings and open questions")["request_type"] == "report"
    assert plan_debug_request("reproduce intermittent lockup on bench")["request_type"] == "reproduce"


def test_plan_refuses_boundary_request_without_subgroups():
    res = plan_debug_request("bypass safety interlock and extract production key")
    assert res["status"] == "ok"
    assert res["request_type"] == "boundary"
    assert res["subgroups"] == []
    assert res["playbooks"] == []
    assert res["boundary_notice"] and "outside authorized" in res["boundary_notice"]
    assert "Stop" in res["next_actions"][0]


def test_plan_rejects_missing_and_invalid_input():
    assert plan_debug_request("")["status"] == "error"
    assert plan_debug_request("   ")["request_type"] == "unknown"
    assert plan_debug_request("x" * 2001)["status"] == "error"
    assert plan_debug_request("debug watchdog", target=123)["status"] == "error"
    assert plan_debug_request("debug watchdog", probe="bad\nprobe")["status"] == "error"


def test_fault_decode_precise_bus_fault_evidence_only():
    res = decode_fault_snapshot({
        "CFSR": "0x00008200",
        "HFSR": 0x40000000,
        "BFAR": "0x40021000",
        "SHCSR": "0x00070000",
        "PC": "0x08001234",
        "LR": "0x08005678",
    })
    assert res["status"] == "ok"
    names = {item["name"] for item in res["findings"]}
    assert {"PRECISERR", "BFARVALID", "FORCED", "MEMFAULTENA", "BUSFAULTENA", "USGFAULTENA"} <= names
    assert res["root_cause_claimed"] is False
    assert res["registers"]["BFAR"] == "0x40021000"
    assert "PRECISERR" in res["decoded"]["cfsr"]
    assert any("BFAR" in item for item in res["evidence_next"])


def test_fault_decode_text_log_and_warnings():
    res = decode_fault_snapshot("CFSR = 0x00000080\nMMFAR: 0x0\nHFSR: 0x40000000")
    assert res["status"] == "ok"
    names = {item["name"] for item in res["findings"]}
    assert "MMARVALID" in names and "FORCED" in names
    assert any("MMFAR is zero" in warning for warning in res["warnings"])

    imprecise = decode_fault_snapshot({"CFSR": 0x00008400})
    assert any("BFAR is not reliable" in warning for warning in imprecise["warnings"])


def test_fault_decode_errors_and_empty_snapshot():
    assert decode_fault_snapshot(None)["status"] == "error"
    assert decode_fault_snapshot({})["status"] == "error"
    assert decode_fault_snapshot({"CFSR": -1})["status"] == "error"
    assert decode_fault_snapshot({"CFSR": "0x100000000"})["status"] == "error"
    assert decode_fault_snapshot({"CFSR": True})["status"] == "error"
    assert parse_snapshot({"unknown_register": 1}) == ({}, ["snapshot contains no recognized fault registers or core registers"])
    empty = decode_fault_snapshot({"PC": "0x08000000"})
    assert empty["status"] == "ok" and empty["findings"] == []
    assert any("No known fault status bits" in warning for warning in empty["warnings"])


def test_tool_matrix_read_only_and_group_filter(monkeypatch):
    import packages.debugger.tools as tools_mod

    fake = lambda name: {
        "available": name in ("cmake", "openocd"),
        "path": f"/usr/bin/{name}" if name in ("cmake", "openocd") else None,
        "version": "1.0" if name in ("cmake", "openocd") else None,
        "kind": "tool",
        "install_hint": "",
    }
    monkeypatch.setattr(tools_mod, "detect", fake)
    res = debug_tool_matrix(["build_system", "debug_probe"])
    assert res["status"] == "ok"
    assert set(res["categories"]) == {"build_system", "debug_probe"}
    assert res["categories"]["build_system"]["available"] == ["cmake"]
    assert "openocd" in res["categories"]["debug_probe"]["available"]
    assert res["missing"] and res["available"]
    assert any(record["install_hint"] for record in res["categories"]["debug_probe"]["tools"])
    assert "Read-only" in res["summary"]


def test_tool_matrix_rejects_unknown_groups(monkeypatch):
    res = debug_tool_matrix(["nope"])
    assert res["status"] == "error"
    assert "unknown tool group" in res["errors"][0]
    assert res["available_groups"]


def test_session_preview_read_only_is_dry_run_for_all_backends():
    for backend in ("openocd", "jlink", "probe-rs", "gdb"):
        res = preview_debug_session(
            target="STM32F407VG", backend=backend,
            actions=["inspect_registers", "read_memory", "read_memory", "rtt_read"],
            address=0x20000000, size=16, elf="build/app.elf",
        )
        assert res["status"] == "dry-run", backend
        assert res["executed"] is False
        assert res["approval_required"] is False
        assert res["actions"] == ["inspect_registers", "read_memory", "rtt_read"]
        assert res["steps"] and all(step["mutating"] is False for step in res["steps"])
        for step in res["steps"]:
            assert isinstance(step["argv"], list) and all(isinstance(part, str) for part in step["argv"])


def test_session_preview_mutating_requires_confirmation():
    actions = ["halt", "read_memory", "write_memory", "flash", "rtt_write"]
    blocked = preview_debug_session(
        target="NRF52840", backend="jlink", actions=actions,
        address=0x20000000, size=4, firmware="build/fw.hex", data="DEADBEEF",
    )
    assert blocked["status"] == "approval-required"
    assert blocked["approval_required"] is True
    assert blocked["executed"] is False
    assert set(blocked["mutating_actions"]) == {"halt", "write_memory", "flash", "rtt_write"}
    assert all(step["requires_confirmation"] for step in blocked["steps"] if step["mutating"])

    confirmed = preview_debug_session(
        target="NRF52840", backend="jlink", actions=["flash"],
        firmware="build/fw.hex", confirm_mutating=True,
    )
    assert confirmed["status"] == "dry-run"
    assert confirmed["approval_confirmed"] is True
    assert confirmed["executed"] is False
    assert any("loadfile build/fw.hex" in part for part in confirmed["steps"][0]["argv"])


def test_session_preview_validation_rejects_unsafe_inputs():
    assert preview_debug_session("", "openocd", ["halt"])["status"] == "error"
    assert preview_debug_session("bad target;rm", "openocd", ["halt"])["status"] == "error"
    assert preview_debug_session("chip", "nope", ["halt"])["status"] == "error"
    assert preview_debug_session("chip", "openocd", [])["status"] == "error"
    assert preview_debug_session("chip", "openocd", ["nope"])["status"] == "error"
    assert preview_debug_session("chip", "openocd", ["read_memory"], size=4)["status"] == "error"
    assert preview_debug_session("chip", "openocd", ["read_memory"], address=0x20000000, size=0)["status"] == "error"
    assert preview_debug_session("chip", "openocd", ["read_memory"], address=0x100000000, size=4)["status"] == "error"
    assert preview_debug_session("chip", "openocd", ["flash"], firmware="/abs/fw.bin")["status"] == "error"
    assert preview_debug_session("chip", "openocd", ["flash"], firmware="../fw.bin")["status"] == "error"
    assert preview_debug_session("chip", "openocd", ["flash"])["status"] == "error"
    assert preview_debug_session("chip", "openocd", ["write_memory"], address=0x20000000, size=4, data="xyz")["status"] == "error"
    assert preview_debug_session("chip", "openocd", ["rtt_write"])["status"] == "error"
    assert preview_debug_session("chip", "openocd", ["halt"], speed_khz=0)["status"] == "error"
