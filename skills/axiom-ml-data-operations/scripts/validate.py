"""Validate a dataset release card. Stdlib only.

Usage:
    python scripts/validate.py                # validate the bundled template
    python scripts/validate.py <card.md>      # validate a produced card

Exit 0 when the card is structurally valid, 1 when it is not, 2 when the
target cannot be read.
"""
from __future__ import annotations

import pathlib
import re
import sys

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_TARGET = SKILL_DIR / "templates" / "dataset-card.template.md"

REQUIRED_SECTIONS = [
    "## Provenance",
    "## License and Privacy",
    "## Schema",
    "## Counts",
    "## Splits",
    "## Synthetic Data",
    "## Feature Contract",
    "## Known Gaps",
    "## Release",
]
HEX64 = re.compile(r"\b[0-9a-fA-F]{64}\b")
SEMVER = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
POSITIONAL_ID = re.compile(r"^\s*-?\s*\d+\s*:")
RELEASE_FIELDS = ("version:", "content_hash:")
FEATURE_FIELDS = ("request:", "response:", "version:", "image_digest:")


def _section(text: str, heading: str) -> str:
    start = text.find(heading)
    if start < 0:
        return ""
    start += len(heading)
    nxt = text.find("\n## ", start)
    return text[start:] if nxt < 0 else text[start:nxt]


def validate(path: pathlib.Path) -> list[str]:
    errors: list[str] = []
    if not path.exists():
        return ["file not found: %s" % path]
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return ["card is empty"]
    if "TODO" in text or "TBD" in text:
        errors.append("card contains unreplaced TODO/TBD markers")
    for section in REQUIRED_SECTIONS:
        if section.lower() not in text.lower():
            errors.append("missing required section: %s" % section)

    for match in HEX64.finditer(text):
        if match.group(0) != match.group(0).lower():
            errors.append("hash is not lowercase: %s" % match.group(0))

    schema = _section(text, "## Schema")
    if "schema_version:" not in schema:
        errors.append("Schema section missing schema_version")
    for line in schema.splitlines():
        if POSITIONAL_ID.match(line):
            errors.append("class id is positional, use a stable string: %s" % line.strip())

    counts = _section(text, "## Counts")
    count_rows = [ln for ln in counts.splitlines()
                  if ln.strip().startswith("|") and "count" not in ln.lower()
                  and not re.match(r"^\|[\s:|-]+\|$", ln)]
    if not count_rows:
        errors.append("Counts table has no data rows")
    for ln in count_rows:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if cells and not cells[-1].isdigit():
            errors.append("count is not a non-negative integer: %s" % ln.strip())

    splits = _section(text, "## Splits").lower()
    for name in ("test", "validation"):
        for line in splits.splitlines():
            if name in line and "synthetic" in line:
                if not re.search(r"(no|none|0)\s+synthetic", line):
                    errors.append("synthetic items declared in %s split: %s"
                                  % (name, line.strip()))

    synthetic = _section(text, "## Synthetic Data")
    for field in ("generator:", "seed:", "output_hash:"):
        if field not in synthetic:
            errors.append("Synthetic Data missing %s" % field)

    feature = _section(text, "## Feature Contract")
    for field in FEATURE_FIELDS:
        if field not in feature:
            errors.append("Feature Contract missing %s" % field)

    release = _section(text, "## Release")
    for field in RELEASE_FIELDS:
        if field not in release:
            errors.append("Release missing %s" % field)
    version = re.search(r"version:\s*(\S+)", release)
    if version and not SEMVER.match(version.group(1)):
        errors.append("release version is not X.Y.Z: %s" % version.group(1))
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
