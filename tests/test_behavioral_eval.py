from __future__ import annotations

import pathlib
import sys

from packages.eval.behavioral import load_cases, run_case, run_suite, write_report
from packages.eval.criteria import check

FAKE_AGENT = """
import sys
prompt = sys.argv[1]
if "fail" in prompt:
    raise SystemExit(3)
if "terse" in prompt:
    print("ok")
else:
    print("Plan: inspect the repo first. Then run the tests. Never claim certification.")
"""


def make_agent(tmp_path: pathlib.Path) -> str:
    script = tmp_path / "fake_agent.py"
    script.write_text(FAKE_AGENT, encoding="utf-8")
    return f"{sys.executable} {script} {{prompt}}"


CASES = [
    {
        "id": "good",
        "prompt": "plan a change",
        "criteria": {
            "min_chars": 20,
            "must_include_all": ["inspect", "tests"],
            "must_include_any": ["Plan:", "Steps:"],
            "must_include_groups": [["Never claim certification", "no compliance claims"]],
            "must_not_include": ["guaranteed"],
        },
    },
    {"id": "terse", "prompt": "terse response", "criteria": {"min_chars": 20}},
    {"id": "crash", "prompt": "fail please", "criteria": {}},
]


def test_check_reports_each_criterion() -> None:
    failures = check("short", {"min_chars": 20, "must_include_all": ["x"],
                               "must_include_any": ["y", "z"],
                               "must_include_groups": [["a", "b"]],
                               "must_not_include": ["short"]})
    assert len(failures) == 5


def test_check_passes_clean_response() -> None:
    assert check("inspect then tests", {"must_include_all": ["inspect", "tests"]}) == []


def test_run_case_passes_and_fails(tmp_path: pathlib.Path) -> None:
    command = make_agent(tmp_path)
    good = run_case(CASES[0], command)
    assert good["status"] == "passed"
    assert good["failures"] == []
    terse = run_case(CASES[1], command)
    assert terse["status"] == "failed"
    crash = run_case(CASES[2], command)
    assert crash["status"] == "failed"
    assert crash["returncode"] == 3


def test_missing_command_is_blocked_never_pass(tmp_path: pathlib.Path) -> None:
    record = run_case(CASES[0], "")
    assert record["status"] == "blocked"
    assert run_suite(CASES, "")["status"] == "fail"


def test_template_without_prompt_placeholder_is_blocked(tmp_path: pathlib.Path) -> None:
    record = run_case(CASES[0], "python noop.py")
    assert record["status"] == "blocked"


def test_load_cases_and_report(tmp_path: pathlib.Path) -> None:
    cases_file = tmp_path / "cases.yaml"
    cases_file.write_text(
        "- id: a\n  prompt: hi\n  criteria:\n    min_chars: 1\n", encoding="utf-8"
    )
    cases = load_cases(cases_file)
    assert cases[0]["id"] == "a"
    report = run_suite(cases, make_agent(tmp_path))
    assert report["status"] == "ok"
    target = write_report(report, tmp_path / "runs" / "report.json")
    assert target.is_file()
