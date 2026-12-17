"""Validate a power budget and bench closure report. Stdlib only.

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
DEFAULT_TARGET = SKILL_DIR / "templates" / "bench-closure-report.template.md"

REQUIRED_SECTIONS = [
    "## Load Inventory",
    "## Battery-Referenced Budget",
    "## Chemistry and Topology",
    "## Headroom",
    "## Thermal",
    "## Inrush",
    "## Fault Behavior",
    "## Bench Closure",
]
LOAD_COLS = ["id", "rail", "state", "voltage", "current_typ_ma",
             "current_max_ma", "duty", "source"]
SOURCES = {"datasheet", "measured", "estimated"}
FAULT_COLS = ["fault", "stimulus", "consequence", "fail_safe_state"]
OPEN_ITEM = re.compile(r"^\s*-\s*\[\s*\]\s*(.*)$")
DONE_ITEM = re.compile(r"^\s*-\s*\[[xX]\]\s*(.*)$")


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


def _number(section: str, name: str, errors: list[str]) -> float | None:
    raw = _field(section, name)
    if raw is None:
        errors.append("missing field %s" % name)
        return None
    try:
        return float(raw.split()[0])
    except ValueError:
        errors.append("field %s is not a number: %r" % (name, raw))
        return None


def validate(path: pathlib.Path) -> list[str]:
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

    header, loads = _table(_section(text, "## Load Inventory"))
    if header != LOAD_COLS:
        errors.append("Load Inventory header must be: %s" % " | ".join(LOAD_COLS))
    else:
        for row in loads:
            if len(row) != len(LOAD_COLS):
                errors.append("Load Inventory row has %d cells, want %d"
                              % (len(row), len(LOAD_COLS)))
                continue
            item = dict(zip(LOAD_COLS, row))
            if item["source"] not in SOURCES:
                errors.append("load %s source must be datasheet, measured or estimated"
                              % item["id"])
            for field in ("current_typ_ma", "current_max_ma", "duty"):
                try:
                    float(item[field])
                except ValueError:
                    errors.append("load %s has a non-numeric %s" % (item["id"], field))

    budget = _section(text, "## Battery-Referenced Budget")
    for field in ("average_battery_ma", "peak_battery_ma", "runtime_h", "runtime_basis"):
        if _field(budget, field) is None:
            errors.append("Battery-Referenced Budget missing %s" % field)
    basis = (_field(budget, "runtime_basis") or "").lower()
    if basis and "provisional" not in basis and "measured" not in basis:
        errors.append("runtime_basis must say measured or provisional")

    chemistry = _section(text, "## Chemistry and Topology")
    for field in ("chemistry", "topology", "rejected_alternatives"):
        if _field(chemistry, field) is None:
            errors.append("Chemistry and Topology missing %s" % field)

    headroom = _section(text, "## Headroom")
    for field in ("v_batt_min_v", "v_in_min_v", "v_out_v", "dropout_mv", "margin_mv"):
        _number(headroom, field, errors)
    margin = _number(headroom, "margin_mv", [])
    if margin is not None and margin <= 0:
        errors.append("headroom margin must be positive at the worst corner")

    thermal = _section(text, "## Thermal")
    t_j = _number(thermal, "t_j_max_c", errors)
    t_a = _number(thermal, "t_a_max_c", errors)
    derating = _number(thermal, "derating_percent", errors)
    if t_j is not None and t_a is not None and t_j < t_a:
        errors.append("junction temperature below ambient")
    if derating is not None and derating < 20:
        errors.append("junction derating under 20 percent of the datasheet maximum")

    inrush = _section(text, "## Inrush")
    i_inrush = _number(inrush, "i_inrush_a", errors)
    source_limit = _number(inrush, "source_limit_a", errors)
    fuse = _number(inrush, "fuse_rating_a", errors)
    if i_inrush is not None and source_limit is not None and i_inrush > source_limit:
        errors.append("inrush exceeds the source current limit")
    if i_inrush is not None and fuse is not None and i_inrush > fuse:
        errors.append("inrush exceeds the fuse rating")

    header, faults = _table(_section(text, "## Fault Behavior"))
    if header != FAULT_COLS:
        errors.append("Fault Behavior header must be: %s" % " | ".join(FAULT_COLS))
    elif len(faults) < 4:
        errors.append("Fault Behavior needs at least four rows")
    else:
        for row in faults:
            if len(row) != len(FAULT_COLS):
                errors.append("Fault Behavior row has %d cells, want %d"
                              % (len(row), len(FAULT_COLS)))
                continue
            item = dict(zip(FAULT_COLS, row))
            for field in ("consequence", "fail_safe_state"):
                if item[field] in ("", "-"):
                    errors.append("fault %s missing %s" % (item["fault"], field))

    closure = _section(text, "## Bench Closure")
    done = 0
    for line in closure.splitlines():
        open_match = OPEN_ITEM.match(line)
        if open_match:
            rest = open_match.group(1)
            if "OPEN" not in rest.upper() or "owner" not in rest.lower():
                errors.append("open closure item needs OPEN and an owner: %s" % line.strip())
        elif DONE_ITEM.match(line):
            done += 1
    if done == 0:
        errors.append("Bench Closure has no completed items")
    if "modeled versus measured" not in closure.lower():
        errors.append("Bench Closure must include a modeled versus measured table")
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
