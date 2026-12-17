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
