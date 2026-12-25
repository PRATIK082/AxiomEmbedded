"""Toolchain wrapper tests (deterministic, no toolchain required)."""
from packages.toolchain.build import parse_diagnostics
from packages.toolchain.detect import TOOLCHAINS, detect


def test_parse_diagnostics_gcc():
    text = "main.c:10:5: error: undeclared identifier\nfoo.c:2:1: warning: unused\n"
    ds = parse_diagnostics(text)
    assert len(ds) == 2
    assert ds[0]["severity"] == "error" and ds[0]["line"] == 10
    assert ds[1]["severity"] == "warning"


def test_detect_missing_tool():
    d = detect("definitely-not-a-tool-xyz")
    assert d["available"] is False
    assert d["path"] is None


def test_toolchains_has_compilers():
    assert "cmake" in TOOLCHAINS
    assert "arm-none-eabi-gcc" in TOOLCHAINS


def test_robot_runner_routing_and_summary(monkeypatch, tmp_path):
    from packages.toolchain import test as tc_test

    monkeypatch.setattr(tc_test, "detect",
                        lambda name: {"available": True, "install_hint": ""})
    monkeypatch.setattr(tc_test, "_run", lambda cmd, cwd, timeout=600: {
        "status": "ok", "returncode": 0, "duration_s": 0.0,
        "_out": "3 tests, 2 passed, 1 failed", "_err": ""})
    for framework, runner in (("robot", "robot"), ("renode-test", "renode-test")):
        res = tc_test.run_tests(framework, tmp_path)
        assert res["framework"] == runner
        assert (res["tests"], res["passed"], res["failed"]) == (3, 2, 1)


def test_robot_runner_reports_missing_binary(monkeypatch, tmp_path):
    from packages.toolchain import test as tc_test

    monkeypatch.setattr(tc_test, "detect", lambda name: {
        "available": False, "install_hint": "pip install robotframework"})
    res = tc_test.run_tests("robot", tmp_path)
    assert res["status"] == "unavailable"
    assert res["install_hint"] == "pip install robotframework"


def test_flash_strategies_preview_argv_without_hardware():
    from packages.toolchain.flash import STRATEGIES, flash

    for strategy in STRATEGIES:
        res = flash(strategy, "fw.bin", dry_run=True)
        assert res["status"] == "dry-run", strategy
        assert res["tool"] == strategy
        assert isinstance(res["command"], list) and res["command"], strategy
        assert all(isinstance(part, str) for part in res["command"]), strategy


def test_flash_alias_and_unknown_tool():
    from packages.toolchain.flash import flash

    assert flash("uf2", "fw.uf2", dry_run=True)["tool"] == "picotool-uf2"
    res = flash("nope", "fw.bin")
    assert res["status"] == "error" and "strategies" in res


def test_flash_missing_binary_fails_closed(monkeypatch):
    import importlib

    flash_mod = importlib.import_module("packages.toolchain.flash")
    monkeypatch.setattr(flash_mod, "detect", lambda name: {
        "available": False, "install_hint": f"install {name}"})
    res = flash_mod.flash("mpremote", "fw.py")
    assert res["status"] == "unavailable"
    assert res["install_hint"] == "install mpremote"


def test_flash_runs_argv_list_without_shell(monkeypatch):
    import importlib

    flash_mod = importlib.import_module("packages.toolchain.flash")
    seen = {}

    def fake_run(cmd, capture_output=False, text=False, timeout=120):
        seen["cmd"] = cmd

        class Result:
            returncode = 0
            stdout = "ok"
            stderr = ""

        return Result()

    monkeypatch.setattr(flash_mod, "detect",
                        lambda name: {"available": True, "install_hint": ""})
    monkeypatch.setattr(flash_mod.subprocess, "run", fake_run)
    res = flash_mod.flash("esptool", "fw.bin", port="COM4", baud=115200,
                          address="0x1000")
    assert res["status"] == "ok"
    assert seen["cmd"][:2] == ["esptool", "--chip"]
    assert "--port" in seen["cmd"] and "COM4" in seen["cmd"]
    assert "0x1000" in seen["cmd"]
