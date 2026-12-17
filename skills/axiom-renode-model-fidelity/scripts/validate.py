"""Validate an emulator fidelity matrix. Stdlib only.

Usage:
    python scripts/validate.py                # validate the bundled template
    python scripts/validate.py <matrix.md>    # validate a produced matrix

Exit 0 when the matrix is structurally valid, 1 when it is not, 2 when the
target cannot be read.
"""
from __future__ import annotations

import pathlib
import re
import sys

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_TARGET = SKILL_DIR / "templates" / "fidelity-matrix.template.md"

REQUIRED_SECTIONS = [
    "## Project Files",
    "## Claims",
    "## CI Recipe",
    "## Model Issues",
    "## Verdict",
]
CLASSES = {"SUPPORTED", "APPROXIMATE", "MISSING", "UNVERIFIED"}
FILE_COLS = ["file", "role", "revision", "sha256", "owner"]
CLAIM_COLS = ["id", "claim", "mechanism", "class", "evidence"]
ISSUE_COLS = ["claim", "symptom", "issue_ref", "workaround", "status", "removal_condition"]
REQUIRED_FILES = (".repl", ".resc", ".robot", ".elf")
VERDICTS = {"PASS", "PASS-WITH-LIMITS", "BLOCKED"}


def _section(text: str, heading: str) -> str:
    start = text.find(heading)
    if start < 0:
        return ""
    start += len(heading)
    nxt = text.find("\n## ", start)
    return text[start:] if nxt < 0 else text[start:nxt]


def _table(section: str) -> tuple[list[str], list[list[str]]]:
    rows = [ln.strip() for ln in section.splitlines() if ln.strip().startswith("|")]
    if not rows:
        return [], []
    header = [c.strip() for c in rows[0].strip("|").split("|")]
    data = []
    for ln in rows[1:]:
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if all(set(c) <= set("-: ") for c in cells):
            continue
        data.append(cells)
    return header, data


def _field(section: str, name: str) -> str | None:
    match = re.search(r"^\s*-\s*%s\s*:\s*(.+)$" % re.escape(name), section, re.M)
    return match.group(1).strip() if match else None


def validate(path: pathlib.Path) -> list[str]:
    errors: list[str] = []
    if not path.exists():
        return ["file not found: %s" % path]
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return ["matrix is empty"]
    if "TODO" in text or "TBD" in text:
        errors.append("matrix contains unreplaced TODO/TBD markers")
    for section in REQUIRED_SECTIONS:
        if section.lower() not in text.lower():
            errors.append("missing required section: %s" % section)

    header, files = _table(_section(text, "## Project Files"))
    if header != FILE_COLS:
        errors.append("Project Files header must be: %s" % " | ".join(FILE_COLS))
    else:
        seen = set()
        for row in files:
            if len(row) != len(FILE_COLS):
                errors.append("Project Files row has %d cells, want %d"
                              % (len(row), len(FILE_COLS)))
                continue
            item = dict(zip(FILE_COLS, row))
            seen.add(item["file"].strip().lower())
            if not re.fullmatch(r"[0-9a-f]{64}", item["sha256"]):
                errors.append("%s sha256 must be 64 lowercase hex characters"
                              % item["file"])
            if not item["owner"] or item["owner"] == "-":
                errors.append("%s has no owner" % item["file"])
        for suffix in REQUIRED_FILES:
            if not any(name.endswith(suffix) for name in seen):
                errors.append("Project Files missing %s" % suffix)

    header, claims = _table(_section(text, "## Claims"))
    classes = {}
    if header != CLAIM_COLS:
        errors.append("Claims header must be: %s" % " | ".join(CLAIM_COLS))
    else:
        ids = set()
        for row in claims:
            if len(row) != len(CLAIM_COLS):
                errors.append("Claims row has %d cells, want %d"
                              % (len(row), len(CLAIM_COLS)))
                continue
            item = dict(zip(CLAIM_COLS, row))
            if item["id"] in ids:
                errors.append("duplicate claim id %s" % item["id"])
            ids.add(item["id"])
            if item["class"] not in CLASSES:
                errors.append("claim %s has unknown class %r" % (item["id"], item["class"]))
                continue
            classes[item["id"]] = item["class"]
            evidence = item["evidence"].lower()
            if not evidence:
                errors.append("claim %s has no evidence" % item["id"])
            if item["class"] == "APPROXIMATE" and "idealization" not in evidence:
                errors.append("APPROXIMATE claim %s must state its idealization" % item["id"])
            if item["class"] == "MISSING" and "hardware" not in evidence:
                errors.append("MISSING claim %s must route to hardware" % item["id"])
            if item["class"] == "UNVERIFIED" and "provisional" not in evidence:
                errors.append("UNVERIFIED claim %s must be marked provisional" % item["id"])
        if not claims:
            errors.append("Claims table has no data rows")

    recipe = _section(text, "## CI Recipe")
    for field in ("simulator_version", "simulator_sha256", "command",
                  "determinism", "artifacts", "fail_on", "retries"):
        if _field(recipe, field) is None:
            errors.append("CI Recipe missing %s" % field)
    if not re.search(r"simulator_sha256:\s*[0-9a-f]{64}\s*$", recipe, re.M):
        errors.append("simulator_sha256 must be 64 lowercase hex characters")
    if (_field(recipe, "retries") or "") not in ("0", "0 "):
        errors.append("CI Recipe retries must be 0 by default")

    header, issues = _table(_section(text, "## Model Issues"))
    if header != ISSUE_COLS:
        errors.append("Model Issues header must be: %s" % " | ".join(ISSUE_COLS))
    else:
        for row in issues:
            if len(row) != len(ISSUE_COLS):
                errors.append("Model Issues row has %d cells, want %d"
                              % (len(row), len(ISSUE_COLS)))
                continue
            item = dict(zip(ISSUE_COLS, row))
            if item["status"] not in ("open", "fixed", "quarantined"):
                errors.append("issue for %s has unknown status %r"
                              % (item["claim"], item["status"]))
            if item["status"] == "open":
                if item["workaround"] in ("", "-"):
                    errors.append("open issue for %s needs a workaround" % item["claim"])
                if item["removal_condition"] in ("", "-"):
                    errors.append("open issue for %s needs a removal condition" % item["claim"])

    verdict = _section(text, "## Verdict")
    value = (_field(verdict, "verdict") or "").upper()
    if value not in VERDICTS:
        errors.append("Verdict must be PASS, PASS-WITH-LIMITS or BLOCKED")
    if value == "PASS" and any(c in ("MISSING", "UNVERIFIED") for c in classes.values()):
        errors.append("PASS verdict is not allowed with MISSING or UNVERIFIED claims")
    if _field(verdict, "claim_count") is None:
        errors.append("Verdict missing claim_count")
    if _field(verdict, "release_use") is None:
        errors.append("Verdict missing release_use")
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
