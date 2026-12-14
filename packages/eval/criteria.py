"""Observable response criteria for behavioral skill evals (stdlib only).

Criteria judge behavior that is visible in the response text, never exact
prose, so a skill may evolve its wording without breaking its eval:

- min_chars: minimum response length.
- must_include_all: every phrase must appear.
- must_include_any: at least one alternative must appear.
- must_include_groups: one phrase from every group must appear.
- must_not_include: no phrase may appear.
"""
from __future__ import annotations


def check(response: str, criteria: dict) -> list[str]:
    """Return failure strings for one response; empty means it passed."""
    if not isinstance(response, str):
        return ["response is not text"]
    if not isinstance(criteria, dict):
        return ["criteria must be an object"]
    failures: list[str] = []
    min_chars = criteria.get("min_chars")
    if isinstance(min_chars, int) and len(response) < min_chars:
        failures.append(f"response shorter than {min_chars} chars")
    for phrase in criteria.get("must_include_all") or []:
        if phrase not in response:
            failures.append(f"missing required phrase: {phrase!r}")
    alternatives = criteria.get("must_include_any") or []
    if alternatives and not any(p in response for p in alternatives):
        failures.append(f"none of the alternative phrases present: {alternatives}")
    for group in criteria.get("must_include_groups") or []:
        if not any(p in response for p in group):
            failures.append(f"no phrase from group: {group}")
    for phrase in criteria.get("must_not_include") or []:
        if phrase in response:
            failures.append(f"forbidden phrase present: {phrase!r}")
    return failures
