"""Behavioral eval harness: real prompts through a user-supplied agent command.

Each case is a prompt plus observable criteria (see packages.eval.criteria).
The command template must contain ``{prompt}``; it is split with shlex and run
once per case, and the record keeps the command, timestamp, exit code and
response so a run is reproducible and auditable. A missing command or a
failed process is reported as blocked/failed - never as a pass.
"""
from __future__ import annotations

import datetime
import json
import os
import pathlib
import shlex
import subprocess

from packages.eval.criteria import check


def load_cases(path: str | pathlib.Path) -> list[dict]:
    """Load a YAML list of cases (id, prompt, criteria) from one file."""
    import yaml

    data = yaml.safe_load(pathlib.Path(path).read_text(encoding="utf-8")) or []
    if not isinstance(data, list):
        raise ValueError("cases file must be a YAML list")
    for case in data:
        if not isinstance(case, dict) or "id" not in case or "prompt" not in case:
            raise ValueError("every case needs an id and a prompt")
    return data


def run_case(case: dict, command: str, timeout: int = 120) -> dict:
    """Run one case through the command template and grade the response."""
    record = {
        "id": case["id"],
        "command": command,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status": "blocked",
        "returncode": None,
        "response": "",
        "failures": ["no agent command configured"],
    }
    if not command or "{prompt}" not in command:
        return record
    argv = [part.replace("{prompt}", case["prompt"])
            for part in shlex.split(command, posix=os.name != "nt")]
    try:
        proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        record["failures"] = [f"command did not run: {exc}"]
        return record
    record["returncode"] = proc.returncode
    record["response"] = proc.stdout
    if proc.returncode != 0:
        record["status"] = "failed"
        record["failures"] = [f"command exited {proc.returncode}: {proc.stderr.strip()[:300]}"]
        return record
    failures = check(proc.stdout, case.get("criteria") or {})
    record["status"] = "passed" if not failures else "failed"
    record["failures"] = failures
    return record


def run_suite(cases: list[dict], command: str, timeout: int = 120) -> dict:
    """Run every case and summarize; blocked cases never count as passes."""
    records = [run_case(case, command, timeout=timeout) for case in cases]
    counts = {"passed": 0, "failed": 0, "blocked": 0}
    for record in records:
        counts[record["status"]] += 1
    return {"status": "ok" if counts["failed"] == 0 and counts["blocked"] == 0 else "fail",
            "command": command, "counts": counts, "cases": records}


def write_report(report: dict, path: str | pathlib.Path) -> pathlib.Path:
    """Persist a run report as JSON (machine-readable, not a transcript)."""
    target = pathlib.Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return target
