"""No-LLM upstream monitor.

Compares configured upstream sources against recorded baselines and reports
which sources need a human review. Deterministic: no model calls, no text
comparison, only branch/file/release metadata.

Manifest (JSON), kept outside the repository when sources are private:

    {
      "sources": [
        {"id": "example", "repo": "owner/name", "mode": "files",
         "ref": "main", "paths": ["skills/**"], "reason": "why monitored"},
        {"id": "example2", "repo": "owner/name", "mode": "release"}
      ]
    }

Baselines (JSON):

    {"sources": {"<id>": {"sha": "...", "files": {"<path>": "<blob sha>"},
                          "release": "v1.2.3"}}}

Rules:
- An incomplete comparison (API error, truncated file list, too many
  commits) is reported as "review-needed", never as "no change".
- Baselines advance only after a human records a disposition; this tool
  never writes them.

Usage:
    python scripts/monitor_upstream.py --manifest M [--baselines B]
        [--out report.md] [--json] [--strict]
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

MAX_COMMITS = 100
MAX_FILE_LIST = 300
SANITIZE_LIMIT = 300
CONTROL = "".join(chr(i) for i in range(32) if i not in (9, 10))


def load_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def validate_manifest(manifest):
    sources = manifest.get("sources")
    if not isinstance(sources, list):
        raise ValueError("manifest: 'sources' must be a list")
    seen = set()
    for s in sources:
        sid = s.get("id")
        if not sid or not isinstance(sid, str):
            raise ValueError("manifest: every source needs a string id")
        if sid in seen:
            raise ValueError("manifest: duplicate source id %r" % sid)
        seen.add(sid)
        repo = s.get("repo", "")
        parts = repo.split("/")
        if len(parts) != 2 or not all(parts):
            raise ValueError("manifest: source %r repo must be owner/name" % sid)
        mode = s.get("mode")
        if mode not in ("files", "release"):
            raise ValueError("manifest: source %r mode must be files|release" % sid)
        if mode == "files":
            paths = s.get("paths") or []
            if not paths or not all(isinstance(p, str) and p for p in paths):
                raise ValueError("manifest: source %r needs non-empty paths" % sid)
    return sources


def matches(path, patterns):
    """True when path matches a prefix, a glob, or a glob against any parent."""
    if not path:
        return False
    for pattern in patterns:
        if path == pattern or path.startswith(pattern.rstrip("*").rstrip("/") + "/"):
            return True
        if fnmatch.fnmatchcase(path, pattern):
            return True
    return False


def sanitize(text, limit=SANITIZE_LIMIT):
    """Strip control characters and neutralize markdown/HTML structure."""
    text = str(text or "")
    for ch in CONTROL:
        text = text.replace(ch, " ")
    for bad, good in (("`", "'"), ("|", "/"), ("[", "("), ("]", ")"), ("<", "("), (">", ")")):
        text = text.replace(bad, good)
    text = " ".join(text.split())
    if len(text) > limit:
        text = text[: limit - 3] + "..."
    return text


def _error_text(exc):
    return "%s: %s" % (type(exc).__name__, exc)


def check_source(source, baseline, api):
    """Return one result dict: status no-change|no-relevant-change|changed|review-needed|new."""
    sid = source["id"]
    result = {"id": sid, "status": "no-change", "reason": "", "files": [],
              "head": None, "release": None}
    try:
        if source["mode"] == "release":
            tag = api.latest_release(source["repo"])
            result["release"] = tag
            old = (baseline or {}).get("release")
            if not old:
                result["status"] = "new"
                result["reason"] = "no recorded baseline"
            elif tag != old:
                result["status"] = "changed"
                result["reason"] = "latest release %s differs from baseline %s" % (tag, old)
            return result

        head = api.branch_head(source["repo"], source.get("ref", "main"))
        result["head"] = head
        old = (baseline or {}).get("sha")
        if not old:
            result["status"] = "new"
            result["reason"] = "no recorded baseline"
            return result
        if head == old:
            return result
        cmp = api.compare(source["repo"], old, head)
        if cmp.get("error"):
            result["status"] = "review-needed"
            result["reason"] = "comparison failed: %s" % cmp["error"]
            return result
        if cmp.get("status") not in ("ahead", "identical"):
            result["status"] = "review-needed"
            result["reason"] = "unexpected comparison status %r" % cmp.get("status")
            return result
        if cmp.get("truncated") or len(cmp.get("files") or []) >= MAX_FILE_LIST:
            result["status"] = "review-needed"
            result["reason"] = "file list incomplete; compare manually"
            return result
        if cmp.get("total_commits", 0) > MAX_COMMITS:
            result["status"] = "review-needed"
            result["reason"] = "%d commits since baseline; review in range mode" % cmp["total_commits"]
            return result
        relevant = []
        for f in cmp.get("files") or []:
            name = f.get("filename") or ""
            prev = f.get("previous_filename") or ""
            if matches(name, source["paths"]) or matches(prev, source["paths"]):
                relevant.append(name or prev)
        if relevant:
            result["status"] = "changed"
            result["files"] = sorted(set(relevant))
            result["reason"] = "%d relevant file(s) changed" % len(result["files"])
        else:
            result["status"] = "no-relevant-change"
            result["reason"] = "commits since baseline touch no monitored path"
        return result
    except Exception as exc:  # noqa: BLE001 - any failure is conservative
        result["status"] = "review-needed"
        result["reason"] = "monitor error: %s" % _error_text(exc)
        return result


def run(manifest, baselines, api):
    sources = validate_manifest(manifest)
    known = (baselines or {}).get("sources") or {}
    return [check_source(s, known.get(s["id"]), api) for s in sources]


def render_report(results):
    lines = ["# Upstream review", "",
             "| Source | Status | Reason | Files |", "|---|---|---|---|"]
    for r in results:
        files = ", ".join(sanitize(f, 80) for f in r["files"][:5])
        if len(r["files"]) > 5:
            files += " (+%d)" % (len(r["files"]) - 5)
        lines.append("| %s | %s | %s | %s |" % (
            sanitize(r["id"], 60), sanitize(r["status"], 40),
            sanitize(r["reason"]), files))
    need = [r["id"] for r in results
            if r["status"] in ("changed", "review-needed", "new")]
    lines += ["", "Needs review: %s" % (", ".join(need) if need else "none"), ""]
    return "\n".join(lines)


class GitHubAPI:
    """Minimal GitHub REST client. Token read from GITHUB_TOKEN, never printed."""

    def __init__(self, token=None, timeout=30):
        self._token = token or os.environ.get("GITHUB_TOKEN") or ""
        self._timeout = timeout

    def _get(self, url):
        req = urllib.request.Request(url, headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "axiom-upstream-monitor"})
        if self._token:
            req.add_header("Authorization", "Bearer " + self._token)
        with urllib.request.urlopen(req, timeout=self._timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def branch_head(self, repo, ref):
        return self._get("https://api.github.com/repos/%s/commits/%s" % (repo, ref))["sha"]

    def compare(self, repo, base, head):
        data = self._get("https://api.github.com/repos/%s/compare/%s...%s" % (repo, base, head))
        return {"status": data.get("status"),
                "total_commits": data.get("total_commits", 0),
                "files": data.get("files") or [],
                "truncated": len(data.get("files") or []) >= MAX_FILE_LIST}

    def latest_release(self, repo):
        return self._get("https://api.github.com/repos/%s/releases/latest" % repo)["tag_name"]


def main(argv=None):
    ap = argparse.ArgumentParser(description="No-LLM upstream monitor")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--baselines")
    ap.add_argument("--out")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)
    try:
        manifest = load_json(args.manifest)
        baselines = load_json(args.baselines) if args.baselines else {}
        results = run(manifest, baselines, GitHubAPI())
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print("monitor: %s" % exc, file=sys.stderr)
        return 2
    report = json.dumps({"sources": results}, indent=2) if args.json else render_report(results)
    if args.out:
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    else:
        print(report)
    if args.strict and any(r["status"] in ("changed", "review-needed", "new") for r in results):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
