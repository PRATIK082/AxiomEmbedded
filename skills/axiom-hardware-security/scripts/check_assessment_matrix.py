"""Validate an axiom-hardware-security assessment matrix YAML. Stdlib + PyYAML."""
from __future__ import annotations
import pathlib
import sys

try:
    import yaml
except Exception:  # pragma: no cover - PyYAML is a repo dependency
    yaml = None  # type: ignore

REQUIRED_CATEGORIES = [
    "debug-interface",
    "memory-interface",
    "firmware",
    "hsm-secure-element",
    "side-channel",
    "fault-injection",
    "rfid-nfc-wireless",
    "ota-update",
    "detection-anti-tamper",
]
ALLOWED_SAFETY_LEVELS = {"bench", "isolated", "shielded", "hil"}
FORBIDDEN_SAFETY_LEVELS = {
    "live",
    "public-road",
    "road",
    "field",
    "fleet",
    "production",
}
ALLOWED_CASE_TYPES = {"positive", "negative"}
REQUIRED_CASE_FIELDS = [
    "id",
    "category",
    "case_type",
    "protocol",
    "objective",
    "expected_secure_result",
    "safety_level",
    "evidence",
    "detection_mapping",
]


def check_matrix(spec: dict) -> list[str]:
    """Return list of error strings; empty means OK."""
    errors: list[str] = []
    if not isinstance(spec, dict):
        return ["matrix must be a mapping"]
    engagement = spec.get("engagement")
    if not isinstance(engagement, dict):
        errors.append("missing engagement block")
        engagement = {}
    for key in (
        "authorization",
        "approver",
        "scope",
        "rules_of_engagement",
        "rework_authorization",
    ):
        val = engagement.get(key)
        if not val:
            errors.append(f"engagement.{key} is required")
    destructive_allowed = engagement.get("destructive_authorized") is True

    cases = spec.get("cases")
    if not isinstance(cases, list) or not cases:
        errors.append("cases must be a non-empty list")
        return errors

    seen_ids: set[str] = set()
    counts: dict[str, dict[str, int]] = {
        cat: {"positive": 0, "negative": 0} for cat in REQUIRED_CATEGORIES
    }
    for index, case in enumerate(cases):
        where = f"cases[{index}]"
        if not isinstance(case, dict):
            errors.append(f"{where}: case must be a mapping")
            continue
        cid = case.get("id")
        if not isinstance(cid, str) or not cid.strip():
            errors.append(f"{where}: id is required")
        else:
            where = f"case {cid}"
            if cid in seen_ids:
                errors.append(f"{where}: duplicate id")
            seen_ids.add(cid)
        for field in REQUIRED_CASE_FIELDS:
            if field == "id":
                continue
            val = case.get(field)
            if field in ("evidence", "detection_mapping"):
                ok = bool(val) if not isinstance(val, (list, dict)) else bool(val)
            else:
                ok = isinstance(val, str) and bool(val.strip())
            if not ok:
                errors.append(f"{where}: missing or empty field '{field}'")
        if "destructive" in case and not isinstance(case["destructive"], bool):
            errors.append(f"{where}: destructive must be true or false")
        category = case.get("category")
        if category not in REQUIRED_CATEGORIES:
            errors.append(
                f"{where}: category {category!r} is not one of {REQUIRED_CATEGORIES}"
            )
        case_type = case.get("case_type")
        if case_type not in ALLOWED_CASE_TYPES:
            errors.append(f"{where}: case_type must be positive or negative")
        safety = case.get("safety_level")
        if safety in FORBIDDEN_SAFETY_LEVELS:
            errors.append(
                f"{where}: safety_level {safety!r} is forbidden; use bench, isolated, shielded or hil"
            )
        elif safety not in ALLOWED_SAFETY_LEVELS:
            errors.append(
                f"{where}: safety_level must be one of {sorted(ALLOWED_SAFETY_LEVELS)}"
            )
        destructive = case.get("destructive") is True
        if destructive and not destructive_allowed:
            errors.append(
                f"{where}: destructive case requires engagement.destructive_authorized: true"
            )
        if category in counts and case_type in ALLOWED_CASE_TYPES:
            counts[category][case_type] += 1

    for category in REQUIRED_CATEGORIES:
        if counts[category]["positive"] < 1:
            errors.append(f"category '{category}' needs at least one positive case")
        if counts[category]["negative"] < 1:
            errors.append(f"category '{category}' needs at least one negative case")
    return errors


def load_matrix(path: str) -> dict:
    p = pathlib.Path(path)
    if not p.exists():
        raise FileNotFoundError(path)
    if yaml is None:
        raise RuntimeError("PyYAML is required to load the assessment matrix")
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: check_assessment_matrix.py <matrix.yaml>")
        return 2
    path = sys.argv[1]
    try:
        spec = load_matrix(path)
    except FileNotFoundError:
        print(f"ERROR: file not found: {path}")
        return 2
    except Exception as exc:
        print(f"ERROR: cannot parse matrix: {exc}")
        return 2
    errs = check_matrix(spec)
    if errs:
        for e in errs:
            print(f"ERROR: {e}")
        return 1
    cases = spec.get("cases", [])
    print(f"OK: {len(cases)} cases across {len(REQUIRED_CATEGORIES)} categories")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
