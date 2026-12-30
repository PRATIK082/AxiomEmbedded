"""Validate an axiom-hardware-security artifact. Stdlib only."""
from __future__ import annotations
import pathlib
import sys

REQUIRED_SECTIONS = [
    "Scope and Authorization",
    "Methodology",
    "Findings",
    "HSM and Secure Element Assessment",
    "Safety and Legal Boundaries",
    "Deliverables",
    "Acceptance Criteria",
]
REQUIRED_STANDARDS = ["NIST SP 800-115", "ISO/SAE 21434"]
ARTIFACT_TYPES = [
    "assessment plan",
    "test matrix",
    "finding record",
    "security assessment report",
    "HSM readiness review",
]
REQUIRED_MARKERS = [
    "Authorized by:",
    "Rules of engagement:",
    "Rework authorization:",
]
SEVERITY_TERMS = ["critical", "high", "medium", "low", "informational"]
FORBIDDEN_TERMS = ["live device", "public road", "third-party device"]


def validate(path: str) -> list[str]:
    """Return list of error strings; empty means OK."""
    errors: list[str] = []
    p = pathlib.Path(path)
    if not p.exists():
        errors.append(f"file not found: {path}")
        return errors
    text = p.read_text(encoding="utf-8")
    if not text.strip():
        errors.append("record is empty")
        return errors
    if "TODO" in text:
        errors.append("record contains unreplaced TODO markers")
    low = text.lower()
    for section in REQUIRED_SECTIONS:
        if section.lower() not in low:
            errors.append(f"missing required section: {section}")
    for std in REQUIRED_STANDARDS:
        if std.lower() not in low:
            errors.append(f"missing standards reference: {std}")
    for marker in REQUIRED_MARKERS:
        if marker.lower() not in low:
            errors.append(f"missing authorization marker: {marker}")
    if not any(term in low for term in SEVERITY_TERMS):
        errors.append(
            "no severity level recorded (critical/high/medium/low/informational)"
        )
    for term in FORBIDDEN_TERMS:
        if term in low and not any(
            neg in low
            for neg in ("not ", "never ", "prohibit", "out of scope", "forbid")
        ):
            errors.append(f"unsafe scope marker without prohibition: {term}")
    return errors


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: validate.py <artifact-path>")
        return 2
    errs = validate(sys.argv[1])
    if errs:
        for e in errs:
            print(f"ERROR: {e}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
