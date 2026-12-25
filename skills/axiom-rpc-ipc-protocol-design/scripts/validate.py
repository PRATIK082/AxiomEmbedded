"""Validate an RPC/IPC protocol specification. Stdlib only.

Usage:
    python scripts/validate.py                # validate the bundled template
    python scripts/validate.py <spec.md>      # validate a produced spec

Exit 0 when the specification is structurally valid, 1 when it is not, 2 when
the target cannot be read.
"""
from __future__ import annotations

import pathlib
import re
import sys

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_TARGET = SKILL_DIR / "templates" / "protocol-spec.template.md"

REQUIRED_SECTIONS = [
    "## Peers and Requirements",
    "## Frame Layout",
    "## Versioning",
    "## Message Semantics",
    "## Routing",
    "## Flow Control",
    "## Timers and Retries",
    "## Error Registry",
    "## Bridge Contract",
    "## Debug and Capture",
    "## Conformance Vectors",
]
FRAME_COLS = ["field", "size", "purpose"]
REQUIRED_FIELDS = ["magic", "version_major", "version_minor", "flags",
                   "header_len", "opcode", "sequence", "correlation",
                   "payload_len"]
SEMANTIC_COLS = ["type", "response", "delivery", "retry"]
REQUIRED_TYPES = ["request", "response", "notify", "stream chunk"]
ERROR_COLS = ["code", "class", "layer", "owner", "meaning"]
ERROR_CLASSES = {"RETRYABLE", "TRANSIENT", "PERMANENT", "THROTTLED", "UNKNOWN"}
ERROR_LAYERS = {"success", "transport", "protocol", "application", "security"}
TIMER_COLS = ["timer", "default", "owner", "on_expiry"]
SIZE = re.compile(r"^\d+\s*B$")
CODE = re.compile(r"^0x[0-9A-F]{4}$")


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
        return ["specification is empty"]
    if "TODO" in text or "TBD" in text:
        errors.append("specification contains unreplaced TODO/TBD markers")
    for section in REQUIRED_SECTIONS:
        if section.lower() not in text.lower():
            errors.append("missing required section: %s" % section)

    header, fields = _table(_section(text, "## Frame Layout"))
    if header != FRAME_COLS:
        errors.append("Frame Layout header must be: %s" % " | ".join(FRAME_COLS))
    else:
        declared = {}
        for row in fields:
            if len(row) != len(FRAME_COLS):
                errors.append("Frame Layout row has %d cells, want %d"
                              % (len(row), len(FRAME_COLS)))
                continue
            declared[row[0]] = row[1]
        for name in REQUIRED_FIELDS:
            if name not in declared:
                errors.append("Frame Layout missing field %s" % name)
            elif not SIZE.match(declared[name]):
                errors.append("field %s size must be a byte count like '2 B'" % name)

    versioning = _section(text, "## Versioning")
    for field in ("major_policy", "minor_policy", "unknown_opcode"):
        if _field(versioning, field) is None:
            errors.append("Versioning missing %s" % field)

    header, rows = _table(_section(text, "## Message Semantics"))
    if header != SEMANTIC_COLS:
        errors.append("Message Semantics header must be: %s" % " | ".join(SEMANTIC_COLS))
    else:
        types = {row[0].lower() for row in rows if len(row) == len(SEMANTIC_COLS)}
        for name in REQUIRED_TYPES:
            if name not in types:
                errors.append("Message Semantics missing type %s" % name)

    routing = _section(text, "## Routing")
    for field in ("addressing", "route_table", "loop_prevention", "discovery"):
        if _field(routing, field) is None:
            errors.append("Routing missing %s" % field)

    flow = _section(text, "## Flow Control")
    for field in ("credits", "watermarks", "drop_policy", "memory_budget"):
        if _field(flow, field) is None:
            errors.append("Flow Control missing %s" % field)

    header, timers = _table(_section(text, "## Timers and Retries"))
    if header != TIMER_COLS:
        errors.append("Timers and Retries header must be: %s" % " | ".join(TIMER_COLS))
    elif len(timers) < 4:
        errors.append("Timers and Retries needs at least four timers")
    else:
        for row in timers:
            if len(row) != len(TIMER_COLS):
                errors.append("timer row has %d cells, want %d"
                              % (len(row), len(TIMER_COLS)))
                continue
            item = dict(zip(TIMER_COLS, row))
            for field in ("owner", "on_expiry", "default"):
                if item[field] in ("", "-"):
                    errors.append("timer %s missing %s" % (item["timer"], field))

    header, codes = _table(_section(text, "## Error Registry"))
    if header != ERROR_COLS:
        errors.append("Error Registry header must be: %s" % " | ".join(ERROR_COLS))
    else:
        seen = set()
        for row in codes:
            if len(row) != len(ERROR_COLS):
                errors.append("error row has %d cells, want %d"
                              % (len(row), len(ERROR_COLS)))
                continue
            item = dict(zip(ERROR_COLS, row))
            if not CODE.match(item["code"]):
                errors.append("error code must be 0x and four uppercase hex digits: %r"
                              % item["code"])
            if item["code"] in seen:
                errors.append("duplicate error code %s" % item["code"])
            seen.add(item["code"])
            if item["layer"] not in ERROR_LAYERS:
                errors.append("error %s has unknown layer %r" % (item["code"], item["layer"]))
            elif item["layer"] != "success" and item["class"] not in ERROR_CLASSES:
                errors.append("error %s has unknown class %r" % (item["code"], item["class"]))
            if not item["owner"]:
                errors.append("error %s has no owner" % item["code"])

    bridge = _section(text, "## Bridge Contract")
    for field in ("control_block", "rings", "barriers", "cache_ownership",
                  "doorbell_recovery", "heartbeat", "reset_states",
                  "version_handshake", "crash_dump"):
        if _field(bridge, field) is None:
            errors.append("Bridge Contract missing %s" % field)

    debug = _section(text, "## Debug and Capture")
    for field in ("tap_points", "capture_format", "codec", "metrics"):
        if _field(debug, field) is None:
            errors.append("Debug and Capture missing %s" % field)

    vectors = _section(text, "## Conformance Vectors")
    for field in ("valid", "boundary", "malformed", "version_mismatch"):
        if _field(vectors, field) is None:
            errors.append("Conformance Vectors missing %s" % field)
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
