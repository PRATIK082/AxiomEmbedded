"""Bump the patch version of the owning skill for every changed path.

Maps each changed path to the nearest ancestor directory containing a
SKILL.md, increments the patch component of that skill's frontmatter
version, and leaves every other path untouched. Stdlib only; dry-run by
default.

Usage:
    python scripts/bump_skill_versions.py [paths ...] [--base SHA --head SHA]
                                         [--root DIR] [--apply]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
VERSION_LINE = re.compile(r"^(version:[ \t]*)(.*?)[ \t]*$")


def changed_paths(base: str, head: str, root: pathlib.Path) -> list[str]:
    """Return added/copied/modified/renamed paths between two revisions."""
    proc = subprocess.run(
        ["git", "diff", "--diff-filter=ACMR", "--name-only", "-z", base, head],
        cwd=root,
        capture_output=True,
        check=True,
    )
    return [p for p in proc.stdout.decode("utf-8", "replace").split("\0") if p]


def owning_skill(relpath: str, root: pathlib.Path) -> pathlib.Path | None:
    """Nearest ancestor directory (inclusive) that contains a SKILL.md."""
    target = (root / relpath).resolve()
    start = target if target.is_dir() else target.parent
    for directory in (start, *start.parents):
        if (directory / "SKILL.md").is_file():
            return directory
        if directory == root:
            break
    return None


def bump_frontmatter(text: str) -> tuple[str, str | None]:
    """Increment the patch version in SKILL.md frontmatter.

    Returns the new text and the previous version, or the input unchanged
    and None when no frontmatter version exists. Raises ValueError for a
    malformed version.
    """
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return text, None
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return text, None
    for i in range(1, end):
        match = VERSION_LINE.match(lines[i].rstrip("\r\n"))
        if not match:
            continue
        raw = match.group(2).strip("'\"")
        sem = SEMVER.match(raw)
        if not sem:
            raise ValueError(f"invalid semver: {raw!r}")
        new_version = f"{sem.group(1)}.{sem.group(2)}.{int(sem.group(3)) + 1}"
        ending = "\r\n" if lines[i].endswith("\r\n") else "\n"
        lines[i] = f"{match.group(1)}{new_version}{ending}"
        return "".join(lines), raw
    return text, None


def plan(paths: list[str], root: pathlib.Path, apply: bool = False) -> list[dict]:
    """Bump each owning skill once, no matter how many of its files changed."""
    results: list[dict] = []
    seen: set[pathlib.Path] = set()
    for relpath in paths:
        directory = owning_skill(relpath, root)
        if directory is None or directory in seen:
            continue
        seen.add(directory)
        skill_md = directory / "SKILL.md"
        text = skill_md.read_text(encoding="utf-8")
        new_text, old = bump_frontmatter(text)
        if apply and old is not None:
            skill_md.write_text(new_text, encoding="utf-8", newline="")
        results.append(
            {
                "skill": directory.name,
                "path": skill_md.relative_to(root).as_posix(),
                "old": old,
                "bumped": old is not None,
            }
        )
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="*", help="changed paths (default: from --base/--head)")
    parser.add_argument("--base", help="base revision")
    parser.add_argument("--head", default="HEAD", help="head revision (default: HEAD)")
    parser.add_argument("--root", default=str(ROOT), help="repository root")
    parser.add_argument("--apply", action="store_true", help="write changes (default: dry run)")
    args = parser.parse_args()

    root = pathlib.Path(args.root).resolve()
    if args.base:
        paths = changed_paths(args.base, args.head, root)
    elif args.paths:
        paths = args.paths
    else:
        parser.error("provide changed paths or --base/--head")
    try:
        results = plan(paths, root, apply=args.apply)
    except ValueError as exc:
        print(json.dumps({"status": "error", "message": str(exc)}))
        return 1
    print(json.dumps({"status": "ok", "applied": args.apply, "skills": results}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
