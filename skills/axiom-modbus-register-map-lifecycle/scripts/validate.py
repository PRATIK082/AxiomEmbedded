"""Validate a Modbus register map release document. Stdlib only.

Usage:
    python scripts/validate.py                 # validate the bundled template
    python scripts/validate.py <release.md>    # validate a produced release

Exit 0 when the release document is structurally valid, 1 when it is not,
2 when the target cannot be read.
"""
from __future__ import annotations

import pathlib
import re
import sys

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_TARGET = SKILL_DIR / "templates" / "register-map-release.template.md"

REQUIRED_SECTIONS = [
    "## Device",
    "## Version",
    "## Allocation",
    "## Lint Report",
    "## RTU Validation",
    "## TCP Validation",
    "## Watchdog Fail-Safe",
    "## Change Log",
]
TABLES = {"coil", "discrete-input", "input-register", "holding-register"}
ACCESS = {"R", "W", "RW"}
KINDS = {"measurement", "status", "config", "actuator", "command", "diagnostic"}
ALLOC_COLS = ["table", "address_pdu", "name", "kind", "data_type", "words",
              "access", "default", "min_max", "safe_state", "since_version"]
WATCHDOG_COLS = ["register", "device", "safe_value", "transition",
                 "timeout_s", "recovery"]
SEMVER = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")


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


def _allocation_errors(section: str) -> list[str]:
    errors: list[str] = []
    header, rows = _table(section)
    if header != ALLOC_COLS:
        return ["Allocation header must be: %s" % " | ".join(ALLOC_COLS)]
    seen: dict[tuple[str, int], str] = {}
    spans: list[tuple[str, int, int, str]] = []
    for row in rows:
        if len(row) != len(ALLOC_COLS):
            errors.append("Allocation row has %d cells, want %d: %s"
                          % (len(row), len(ALLOC_COLS), " | ".join(row)))
            continue
        item = dict(zip(ALLOC_COLS, row))
        if item["table"] not in TABLES:
            errors.append("unknown table %r for %s" % (item["table"], item["name"]))
        if item["kind"] not in KINDS:
            errors.append("unknown kind %r for %s" % (item["kind"], item["name"]))
        if item["access"] not in ACCESS:
            errors.append("unknown access %r for %s" % (item["access"], item["name"]))
        try:
            address = int(item["address_pdu"])
            words = int(item["words"])
        except ValueError:
            errors.append("address_pdu and words must be integers for %s" % item["name"])
            continue
        if words < 1:
            errors.append("words must be >= 1 for %s" % item["name"])
            continue
        if address < 0 or address + words - 1 > 65535:
            errors.append("range overflow for %s at %d" % (item["name"], address))
        key = (item["table"], address)
        if key in seen:
            errors.append("duplicate address %s at %d (%s and %s)"
                          % (key[0], address, seen[key], item["name"]))
        seen[key] = item["name"]
        spans.append((item["table"], address, address + words - 1, item["name"]))
        if item["access"] in ("W", "RW"):
            for field in ("default", "min_max", "safe_state"):
                if item[field] in ("", "-"):
                    errors.append("writable %s missing %s" % (item["name"], field))
    for i, (table_a, lo_a, hi_a, name_a) in enumerate(spans):
        for table_b, lo_b, hi_b, name_b in spans[i + 1:]:
            if table_a == table_b and lo_a <= hi_b and lo_b <= hi_a:
                errors.append("overlap between %s and %s in %s"
                              % (name_a, name_b, table_a))
    return errors


def _watchdog_errors(section: str, allocation: str) -> list[str]:
    errors: list[str] = []
    header, rows = _table(section)
    if header != WATCHDOG_COLS:
        return ["Watchdog header must be: %s" % " | ".join(WATCHDOG_COLS)]
    covered = set()
    for row in rows:
        if len(row) != len(WATCHDOG_COLS):
            errors.append("Watchdog row has %d cells, want %d"
                          % (len(row), len(WATCHDOG_COLS)))
            continue
        item = dict(zip(WATCHDOG_COLS, row))
        try:
            covered.add(int(item["register"]))
        except ValueError:
            errors.append("watchdog register is not an integer: %r" % item["register"])
        try:
            if int(item["timeout_s"]) <= 0:
                errors.append("watchdog timeout must be positive for %s" % item["register"])
        except ValueError:
            errors.append("watchdog timeout is not an integer: %r" % item["timeout_s"])
    alloc_header, alloc_rows = _table(allocation)
    for row in alloc_rows:
        if len(row) != len(ALLOC_COLS):
            continue
        item = dict(zip(ALLOC_COLS, row))
        if item["kind"] == "actuator" and item["address_pdu"].isdigit():
            if int(item["address_pdu"]) not in covered:
                errors.append("actuator %s has no watchdog entry" % item["name"])
    return errors


def validate(path: pathlib.Path) -> list[str]:
    errors: list[str] = []
    if not path.exists():
        return ["file not found: %s" % path]
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return ["release document is empty"]
    if "TODO" in text or "TBD" in text:
        errors.append("release document contains unreplaced TODO/TBD markers")
    for section in REQUIRED_SECTIONS:
        if section.lower() not in text.lower():
            errors.append("missing required section: %s" % section)

    version = _section(text, "## Version")
    match = re.search(r"map_version:\s*(\S+)", version)
    if not match or not SEMVER.match(match.group(1)):
        errors.append("Version section needs map_version X.Y.Z")
    if not re.search(r"version_register:\s*\d+", version):
        errors.append("Version section needs a readable version_register address")

    allocation = _section(text, "## Allocation")
    errors.extend(_allocation_errors(allocation))

    lint = _section(text, "## Lint Report")
    for line in lint.splitlines():
        if re.match(r"^\s*[-*]?\s*ERROR\b", line, re.I):
            errors.append("open lint error: %s" % line.strip())

    for heading in ("## RTU Validation", "## TCP Validation"):
        body = _section(text, heading).lower()
        if "capture" not in body:
            errors.append("%s must reference capture evidence" % heading)

    errors.extend(_watchdog_errors(_section(text, "## Watchdog Fail-Safe"), allocation))

    change_log = _section(text, "## Change Log")
    if not re.search(r"^\s*-\s*[0-9]+\.[0-9]+\.[0-9]+", change_log, re.M):
        errors.append("Change Log has no versioned entry")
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
