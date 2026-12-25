"""Validate an axiom-framework-stm32cube artifact. Stdlib only.

Usage:
    python validate.py             # self-check this skill package
    python validate.py <artifact>  # validate one Cube project record
"""
from __future__ import annotations

import pathlib
import sys

SKILL_DIR = pathlib.Path(__file__).resolve().parents[1]
TEXT_EXTS = {".md", ".yaml", ".yml", ".py", ".json", ".c", ".h", ".ioc", ".ld"}

# Sections every Cube change record must carry.
REQUIRED_SECTIONS = [
    ".ioc Change",
    "Generated Diff",
    "Clock Budget",
    "Priority Budget",
    "DMA and Cache",
    "Startup and Linker",
    "Part Identity",
    "Bring-Up Evidence",
]

# Fields whose absence hides a stale device or an unverified configuration.
REQUIRED_MARKERS = [
    ".ioc",
    "HSE_VALUE",
    "__NVIC_PRIO_BITS",
    "VTOR",
    "device ID",
]

# Body sections this SKILL.md contract must keep.
SKILL_SECTIONS = ["Purpose", "Execution Workflow", "Tool Invocations",
                  "Acceptance Criteria", "References"]

COMPANION_FILES = [
    "manifest.yaml",
    "references/overview.md",
    "references/regeneration-review.md",
    "checklists/review.yaml",
    "templates/ioc-change-record.template.md",
    "tests/evals.json",
]

ARTIFACT_TYPES = [".ioc project", "generated peripheral init", "linker script",
                  "clock configuration record", "bring-up report"]


def _ascii_errors(root: pathlib.Path) -> list[str]:
    errors = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_EXTS:
            continue
        if "__pycache__" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if any(ord(ch) > 127 for ch in text):
            errors.append(f"non-ASCII content: {path.relative_to(root)}")
    return errors


def validate_package() -> list[str]:
    """Self-check: structure, companion files, ASCII. No arguments needed."""
    errors = []
    skill_md = SKILL_DIR / "SKILL.md"
    if not skill_md.exists():
        return ["SKILL.md missing"]
    text = skill_md.read_text(encoding="utf-8")
    for section in SKILL_SECTIONS:
        if f"## {section}" not in text:
            errors.append(f"SKILL.md missing section: {section}")
    for rel in COMPANION_FILES:
        if not (SKILL_DIR / rel).exists():
            errors.append(f"companion file missing: {rel}")
    if not list((SKILL_DIR / "templates").glob("*")):
        errors.append("templates/ is empty")
    if not list((SKILL_DIR / "references").glob("*")):
        errors.append("references/ is empty")
    errors.extend(_ascii_errors(SKILL_DIR))
    return errors


def validate(path: str) -> list[str]:
    """Return error strings for one artifact; empty means OK."""
    p = pathlib.Path(path)
    if not p.exists():
        return [f"file not found: {path}"]
    text = p.read_text(encoding="utf-8")
    if not text.strip():
        return ["record is empty"]
    errors = []
    if "TODO" in text:
        errors.append("record contains unreplaced TODO markers")
    low = text.lower()
    for section in REQUIRED_SECTIONS:
        if section.lower() not in low:
            errors.append(f"missing required section: {section}")
    for marker in REQUIRED_MARKERS:
        if marker.lower() not in low:
            errors.append(f"missing required field: {marker}")
    if not any(t in low for t in ARTIFACT_TYPES):
        errors.append("artifact does not declare a known artifact type")
    if "dma" in low and "cache" in low and "maintenance" not in low:
        errors.append("DMA with a data cache needs a maintenance policy")
    if "edited outside user code" in low:
        errors.append("generated files are never hand-edited outside USER CODE")
    return errors


def main() -> int:
    if len(sys.argv) > 1:
        errors = validate(sys.argv[1])
        subject = sys.argv[1]
    else:
        errors = validate_package()
        subject = str(SKILL_DIR)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: {subject}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
