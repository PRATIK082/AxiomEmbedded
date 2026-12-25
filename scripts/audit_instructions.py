# SPDX-License-Identifier: Apache-2.0
"""Audit instruction files for bloat, duplication and dangling links.

Usage: python scripts/audit_instructions.py [--strict] [--dup-threshold N]
Exit code is 0 unless --strict is given and findings exist.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.instructions_audit import scan  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--dup-threshold", type=int, default=20)
    args = parser.parse_args(argv)
    report = scan(args.root, dup_threshold=args.dup_threshold)
    report["duplicates"] = report["duplicates"][:10]
    print(json.dumps(report, indent=2))
    if args.strict and (report["bloat"] or report["duplicates"] or report["dangling"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
