# SPDX-License-Identifier: Apache-2.0
"""MCP and CLI wiring tests for embedded debugging tools."""

import io
import json
import subprocess
import sys

from axiom_mcp.server import TOOLS, check, dispatch, serve

NEW_TOOLS = ["debug_plan", "debug_tool_matrix", "debug_fault_decode", "debug_session_preview"]


def _call(name: str, arguments: dict | None = None):
    req = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
           "params": {"name": name, "arguments": arguments or {}}}
    stdin, stdout = io.StringIO(json.dumps(req) + "\n"), io.StringIO()
    assert serve(stdin, stdout) == 0
    return json.loads(stdout.getvalue())


def test_debug_tools_registered_with_valid_schemas():
    assert set(NEW_TOOLS) <= set(TOOLS)
    for name in NEW_TOOLS:
        spec = TOOLS[name]
        assert spec["description"]
        schema = spec["inputSchema"]
        assert schema["type"] == "object"
        assert isinstance(schema.get("properties"), dict)
        for required in schema.get("required", []):
            assert required in schema["properties"]


def test_mcp_check_counts_all_tools():
    report = check()
    assert report["status"] == "ok"
    assert report["tool_count"] == len(TOOLS)
    assert set(NEW_TOOLS) <= set(report["tools"])


def test_debug_plan_mcp_and_boundary():
    ok = _call("debug_plan", {"request": "build fails with linker error", "toolchain": "gcc"})["result"]
    assert ok["status"] == "ok"
    assert ok["request_type"] == "build"
    assert "build" in ok["subgroups"]
    assert ok["context"]["toolchain"] == "gcc"

    boundary = _call("debug_plan", {"request": "disable protection and steal key"})["result"]
    assert boundary["request_type"] == "boundary"
    assert boundary["subgroups"] == []
    assert boundary["boundary_notice"]


def test_debug_tool_matrix_mcp_handles_groups(monkeypatch):
    import packages.debugger.tools as tools_mod

    monkeypatch.setattr(tools_mod, "detect", lambda name: {
        "available": name == "cmake", "path": "/bin/cmake" if name == "cmake" else None,
        "version": "3.29" if name == "cmake" else None, "kind": "build", "install_hint": "",
    })
    res = _call("debug_tool_matrix", {"groups": ["build_system"]})["result"]
    assert res["status"] == "ok"
    assert set(res["categories"]) == {"build_system"}
    assert res["categories"]["build_system"]["available"] == ["cmake"]
    err = _call("debug_tool_matrix", {"groups": ["bad"]})["result"]
    assert err["status"] == "error"


def test_debug_fault_decode_mcp_object_and_text():
    obj = _call("debug_fault_decode", {
        "snapshot": {"CFSR": "0x00008200", "BFAR": "0x40021000", "HFSR": "0x40000000"},
    })["result"]
    assert obj["status"] == "ok"
    assert obj["root_cause_claimed"] is False
    assert {"PRECISERR", "BFARVALID", "FORCED"} <= {item["name"] for item in obj["findings"]}

    text = _call("debug_fault_decode", {"snapshot": "CFSR=0x00000080\nMMFAR=0x20001000"})["result"]
    assert text["status"] == "ok"
    assert "MMARVALID" in text["decoded"]["cfsr"]


def test_debug_session_preview_mcp_confirmation_gate():
    blocked = _call("debug_session_preview", {
        "target": "STM32F407VG", "backend": "openocd", "actions": ["halt"],
    })["result"]
    assert blocked["status"] == "approval-required"
    assert blocked["executed"] is False

    read_only = _call("debug_session_preview", {
        "target": "STM32F407VG", "backend": "probe-rs", "actions": ["inspect_registers"],
    })["result"]
    assert read_only["status"] == "dry-run"
    assert read_only["approval_required"] is False

    confirmed = _call("debug_session_preview", {
        "target": "STM32F407VG", "backend": "gdb", "actions": ["flash"],
        "firmware": "build/fw.elf", "elf": "build/fw.elf", "confirm_mutating": True,
    })["result"]
    assert confirmed["status"] == "dry-run"
    assert confirmed["executed"] is False


def test_cli_debug_subcommands_mirror_mcp(tmp_path):
    env_cmd = [sys.executable, "-m", "axiom_cli", "debug"]
    plan = subprocess.run(env_cmd + ["plan", "uart log capture", "--target", "STM32F407VG"],
                          capture_output=True, text=True)
    assert plan.returncode == 0, plan.stderr
    data = json.loads(plan.stdout)
    assert data["request_type"] == "observe"
    assert data["context"]["target"] == "STM32F407VG"

    tools = subprocess.run(env_cmd + ["tools", "--groups", "simulator"], capture_output=True, text=True)
    assert tools.returncode == 0, tools.stderr
    assert set(json.loads(tools.stdout)["categories"]) == {"simulator"}

    snap = tmp_path / "fault.json"
    snap.write_text(json.dumps({"CFSR": "0x00008200", "BFAR": "0x40021000"}), encoding="utf-8")
    decode = subprocess.run(env_cmd + ["decode-fault", "--snapshot", str(snap)],
                            capture_output=True, text=True)
    assert decode.returncode == 0, decode.stderr
    assert "PRECISERR" in json.loads(decode.stdout)["decoded"]["cfsr"]

    inline = subprocess.run(env_cmd + ["decode-fault", "--register", "CFSR=0x00008200"],
                            capture_output=True, text=True)
    assert inline.returncode == 0, inline.stderr
    assert "BFARVALID" in json.loads(inline.stdout)["decoded"]["cfsr"]

    blocked = subprocess.run(
        env_cmd + ["session-preview", "--target", "CHIP", "--backend", "jlink", "--actions", "halt"],
        capture_output=True, text=True,
    )
    assert blocked.returncode == 1
    assert json.loads(blocked.stdout)["status"] == "approval-required"

    preview = subprocess.run(
        env_cmd + ["session-preview", "--target", "CHIP", "--backend", "jlink",
                   "--actions", "inspect_registers", "--confirm-mutating"],
        capture_output=True, text=True,
    )
    assert preview.returncode == 0, preview.stderr
    assert json.loads(preview.stdout)["status"] == "dry-run"


def test_cli_debug_plan_boundary_and_errors():
    boundary = subprocess.run(
        [sys.executable, "-m", "axiom_cli", "debug", "plan", "bypass safety interlock"],
        capture_output=True, text=True,
    )
    assert boundary.returncode == 0, boundary.stderr
    assert json.loads(boundary.stdout)["request_type"] == "boundary"
    bad = subprocess.run(
        [sys.executable, "-m", "axiom_cli", "debug", "decode-fault", "--register", "bad"],
        capture_output=True, text=True,
    )
    assert bad.returncode == 1
    assert json.loads(bad.stdout)["status"] == "error"
