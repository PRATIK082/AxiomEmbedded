"""Validate a handoff verification report. Stdlib only.

Usage:
    python scripts/validate.py                # validate the bundled template
    python scripts/validate.py <report.md>    # validate a produced report

Exit 0 when the report is structurally valid, 1 when it is not, 2 when the
target cannot be read.
"""
from __future__ import annotations

import pathlib
import re
import sys

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_TARGET = SKILL_DIR / "templates" / "verification-report.template.md"

REQUIRED_SECTIONS = [
    "## Context",
    "## Manifest",
    "## File Results",
    "## Rule Trail",
    "## Retrieval Record",
]
VERDICTS = ("ACCEPT", "REJECT", "INCOMPLETE")
RULE_IDS = ["HB-%03d" % n for n in range(1, 15)]
MANIFEST_DIGEST = re.compile(r"manifest_sha256:\s*([0-9a-f]{64})\s*$", re.M)
ANY_HEX_64 = re.compile(r"\b[0-9a-fA-F]{64}\b")
RULE_LINE = re.compile(r"^- (HB-\d{3}) .*: (pass|fail)\b")
FILE_ROW = re.compile(r"^\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|$")


def _section(text: str, heading: str) -> str:
    """Return the body of one level-2 section."""
    start = text.find(heading)
    if start < 0:
        return ""
    start += len(heading)
    nxt = text.find("\n## ", start)
    return text[start:] if nxt < 0 else text[start:nxt]


def validate(path: pathlib.Path) -> list[str]:
    """Return a list of error strings; empty means OK."""
    errors: list[str] = []
    if not path.exists():
        return ["file not found: %s" % path]
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return ["report is empty"]
    if "TODO" in text or "TBD" in text:
        errors.append("report contains unreplaced TODO/TBD markers")
    for section in REQUIRED_SECTIONS:
        if section.lower() not in text.lower():
            errors.append("missing required section: %s" % section)

    verdicts = [ln for ln in text.splitlines()
                if ln.strip().upper().startswith("VERDICT:")]
    if not verdicts:
        errors.append("missing 'Verdict:' line")
    else:
        value = verdicts[0].split(":", 1)[1].strip().upper()
        if not any(v in value for v in VERDICTS):
            errors.append("verdict must be ACCEPT, REJECT or INCOMPLETE")

    if not MANIFEST_DIGEST.search(text):
        errors.append("missing manifest_sha256 with 64 lowercase hex characters")
    for match in ANY_HEX_64.finditer(text):
        if match.group(0) != match.group(0).lower():
            errors.append("digest is not lowercase: %s" % match.group(0))

    rows = [ln for ln in _section(text, "## File Results").splitlines()
            if ln.strip().startswith("|")]
    data_rows = [ln for ln in rows
                 if not re.match(r"^\|[\s:|-]+\|$", ln) and "path" not in ln.lower()]
    if not data_rows:
        errors.append("File Results table has no data rows")
    for ln in data_rows:
        match = FILE_ROW.match(ln.strip())
        if not match:
            errors.append("File Results row is not a 5-column table row: %s" % ln.strip())
            continue
        result = match.group(5).strip().lower()
        if not (result.startswith("accept") or result.startswith("reject")):
            errors.append("File Results row needs accept or reject: %s" % ln.strip())

    trail = {}
    for ln in _section(text, "## Rule Trail").splitlines():
        match = RULE_LINE.match(ln.strip())
        if match:
            trail[match.group(1)] = match.group(2)
    for rule in RULE_IDS:
        if rule not in trail:
            errors.append("rule trail missing %s" % rule)

    record = _section(text, "## Retrieval Record").lower()
    for field in ("method:", "source_record:", "local_copy:"):
        if field not in record:
            errors.append("Retrieval Record missing %s" % field)
    return errors


def main(argv: list[str]) -> int:
    target = pathlib.Path(argv[1]) if len(argv) > 1 else DEFAULT_TARGET
    try:
        errors = validate(target)
    except (OSError, UnicodeDecodeError) as exc:
        print("ERROR: cannot read %s: %s" % (target, exc))
        return 2
    if errors:
        for err in errors:
            print("ERROR: %s" % err)
        return 1
    print("OK: %s" % target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
