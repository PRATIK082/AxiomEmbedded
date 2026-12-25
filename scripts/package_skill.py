"""Package one skill into a deterministic single-file .skill archive.

The archive contains only the runtime payload (SKILL.md plus references,
scripts and assets), rooted in a folder named after the skill. Entries are
sorted, timestamps and permissions are fixed, CRLF is normalized to LF, and
the result is verified before it is reported, so identical content always
produces an identical archive.

Usage:
    python scripts/package_skill.py <skill-id> [--out DIR] [--root DIR]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
INCLUDE = ("SKILL.md", "references", "scripts", "assets")
EXCLUDE_DIRS = {"__pycache__", "tests", "evals"}
FIXED_DATE = (1980, 1, 1, 0, 0, 0)
FIXED_MODE = 0o644


def payload_files(skill_dir: pathlib.Path) -> list[pathlib.Path]:
    """Runtime files of a skill, sorted by archive-relative path."""
    files: list[pathlib.Path] = []
    for name in INCLUDE:
        entry = skill_dir / name
        if entry.is_file():
            files.append(entry)
        elif entry.is_dir():
            for candidate in entry.rglob("*"):
                rel = candidate.relative_to(skill_dir)
                if not candidate.is_file():
                    continue
                if set(rel.parts) & EXCLUDE_DIRS:
                    continue
                if candidate.suffix == ".pyc":
                    continue
                if any(part.startswith(".") for part in rel.parts):
                    continue
                files.append(candidate)
    return sorted(files, key=lambda f: f.relative_to(skill_dir).as_posix())


def build(skill_dir: pathlib.Path, out_path: pathlib.Path) -> dict:
    """Write the archive and verify it; returns a report with its digest."""
    if not (skill_dir / "SKILL.md").is_file():
        raise FileNotFoundError(f"SKILL.md not found in {skill_dir}")
    files = payload_files(skill_dir)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            rel = path.relative_to(skill_dir).as_posix()
            info = zipfile.ZipInfo(f"{skill_dir.name}/{rel}", date_time=FIXED_DATE)
            info.external_attr = FIXED_MODE << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes().replace(b"\r\n", b"\n"))
    with zipfile.ZipFile(out_path) as archive:
        corrupt = archive.testzip()
        if corrupt is not None:
            raise ValueError(f"corrupt archive entry: {corrupt}")
        names = archive.namelist()
        if f"{skill_dir.name}/SKILL.md" not in names:
            raise ValueError("archive is missing the root SKILL.md")
    return {
        "skill": skill_dir.name,
        "archive": str(out_path),
        "entries": len(names),
        "sha256": hashlib.sha256(out_path.read_bytes()).hexdigest(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("skill_id")
    parser.add_argument("--out", default=str(ROOT / "dist"))
    parser.add_argument("--root", default=str(ROOT))
    args = parser.parse_args()
    root = pathlib.Path(args.root).resolve()
    try:
        report = build(root / "skills" / args.skill_id, pathlib.Path(args.out) / f"{args.skill_id}.skill")
    except (FileNotFoundError, ValueError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}))
        return 1
    print(json.dumps({"status": "ok", **report}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
