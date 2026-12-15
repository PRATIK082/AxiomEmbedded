"""Validate an OTA rollout plan. Stdlib only.

Usage:
    python scripts/validate.py                # validate the bundled template
    python scripts/validate.py <plan.md>      # validate a produced plan

Exit 0 when the plan is structurally valid, 1 when it is not, 2 when the
target cannot be read.
"""
from __future__ import annotations

import pathlib
import re
import sys

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_TARGET = SKILL_DIR / "templates" / "rollout-plan.template.md"

REQUIRED_SECTIONS = [
    "## Release",
    "## Waves",
    "## Halt Criteria",
    "## Reconciliation",
    "## Rollback",
    "## Closure",
]
HEX64 = re.compile(r"\b[0-9a-fA-F]{64}\b")
WAVE_COLS = ["wave", "audience", "size_percent", "observation_window_h", "halt_owner"]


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


def validate(path: pathlib.Path) -> list[str]:
    errors: list[str] = []
    if not path.exists():
        return ["file not found: %s" % path]
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return ["plan is empty"]
    if "TODO" in text or "TBD" in text:
        errors.append("plan contains unreplaced TODO/TBD markers")
    for section in REQUIRED_SECTIONS:
        if section.lower() not in text.lower():
            errors.append("missing required section: %s" % section)

    release = _section(text, "## Release")
    for field in ("release_id:", "manifest_sha256:", "signing_key_id:", "expires:"):
        if field not in release:
            errors.append("Release missing %s" % field)
    if not re.search(r"manifest_sha256:\s*[0-9a-f]{64}\s*$", release, re.M):
        errors.append("manifest_sha256 must be 64 lowercase hex characters")
    for match in HEX64.finditer(text):
        if match.group(0) != match.group(0).lower():
            errors.append("hash is not lowercase: %s" % match.group(0))

    header, waves = _table(_section(text, "## Waves"))
    if header != WAVE_COLS:
        errors.append("Waves header must be: %s" % " | ".join(WAVE_COLS))
    else:
        if len(waves) < 3:
            errors.append("Waves needs at least three waves (lab, canary, full)")
        previous = -1
        for row in waves:
            if len(row) != len(WAVE_COLS):
                errors.append("Waves row has %d cells, want %d" % (len(row), len(WAVE_COLS)))
                continue
            item = dict(zip(WAVE_COLS, row))
            try:
                size = int(item["size_percent"])
            except ValueError:
                errors.append("size_percent is not an integer: %r" % item["size_percent"])
                continue
            if not 0 <= size <= 100:
                errors.append("size_percent out of range: %d" % size)
            if size < previous:
                errors.append("wave sizes must not decrease: %d after %d" % (size, previous))
            previous = size
            if not item["halt_owner"]:
                errors.append("wave %s has no halt owner" % item["wave"])
        if waves and int(dict(zip(WAVE_COLS, waves[-1]))["size_percent"]) != 100:
            errors.append("final wave must reach 100 percent")

    halt = _section(text, "## Halt Criteria")
    halt_lines = [ln for ln in halt.splitlines() if ln.strip().startswith("-")]
    if len(halt_lines) < 3:
        errors.append("Halt Criteria needs at least three criteria")
    for line in halt_lines:
        if "threshold" not in line.lower():
            errors.append("halt criterion without a threshold: %s" % line.strip())
        if "owner" not in line.lower():
            errors.append("halt criterion without an owner: %s" % line.strip())

    reconcile = _section(text, "## Reconciliation")
    for field in ("desired_state:", "reported_state:", "stuck_classes:", "retry_policy:"):
        if field not in reconcile:
            errors.append("Reconciliation missing %s" % field)

    rollback = _section(text, "## Rollback")
    for field in ("trigger:", "rehearsal:", "data_compatibility:", "anti_rollback:"):
        if field not in rollback:
            errors.append("Rollback missing %s" % field)
    if "power cut" not in rollback.lower():
        errors.append("Rollback must record a power-cut rehearsal")

    closure = _section(text, "## Closure")
    for field in ("fleet_state_archived:", "known_issues:"):
        if field not in closure:
            errors.append("Closure missing %s" % field)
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
