# SPDX-License-Identifier: Apache-2.0
"""Generate or verify ``registries/skill-matcher.json`` from the catalog.

The matcher index is derived data: ``skills/catalog.yaml`` stays the single
source of truth, and this writer keeps the keyword index in sync with it.

Usage:
    python scripts/build_skill_matcher.py          # write
    python scripts/build_skill_matcher.py --check  # verify; exit 1 if stale
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from packages.skills.matcher import build_index  # noqa: E402


def render(root: pathlib.Path = ROOT) -> str:
    """Canonical JSON text of the matcher index for a repository root."""
    catalog = yaml.safe_load(
        (root / "skills" / "catalog.yaml").read_text(encoding="utf-8"))
    return json.dumps(build_index(catalog), indent=2, sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="Verify only; exit 1 if stale.")
    ap.add_argument("--root", default=str(ROOT))
    ns = ap.parse_args(argv)
    root = pathlib.Path(ns.root)
    out = root / "registries" / "skill-matcher.json"
    text = render(root)
    if ns.check:
        current = out.read_text(encoding="utf-8") if out.exists() else ""
        if current != text:
            print("skill-matcher.json is stale; "
                  "run scripts/build_skill_matcher.py")
            return 1
        print("skill-matcher.json is current")
        return 0
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {out.relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
