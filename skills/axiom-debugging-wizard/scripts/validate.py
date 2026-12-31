"""Validate a debugging-wizard routing artifact. Stdlib only."""
from __future__ import annotations

import pathlib
import sys


REQUIRED_SECTIONS = [
    "Request Intake",
    "Subgroup Selection",
    "Evidence Plan",
    "Fix or Update Plan",
    "Verification",
    "Deliverables",
    "Acceptance Criteria",
    "Acceptance",
]
REQUIRED_STANDARDS = ["IEEE 1044", "Arm CoreSight"]
REQUIRED_MARKERS = ["Target:", "Owner:", "Evidence:"]
ARTIFACT_TYPES = ["report", "manifest"]


def validate(path: str) -> list[str]:
    """Return error strings for a routing artifact; empty means OK."""
    errors: list[str] = []
    p = pathlib.Path(path)
    if not p.exists():
        return [f"file not found: {path}"]
    text = p.read_text(encoding="utf-8")
    if not text.strip():
        return ["record is empty"]
    if "TODO" in text:
        errors.append("record contains unreplaced TODO markers")
    lower = text.lower()
    for section in REQUIRED_SECTIONS:
        if section.lower() not in lower:
            errors.append(f"missing required section: {section}")
    for standard in REQUIRED_STANDARDS:
        if standard.lower() not in lower:
            errors.append(f"missing standards reference: {standard}")
    for marker in REQUIRED_MARKERS:
        if marker.lower() not in lower:
            errors.append(f"missing required marker: {marker}")
    return errors


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: validate.py <routing-artifact-path>")
        return 2
    errs = validate(sys.argv[1])
    if errs:
        for err in errs:
            print(f"ERROR: {err}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
