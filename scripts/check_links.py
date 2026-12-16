"""Check external http(s) links found in Markdown files for link rot.

Local relative links are already audited by scripts/audit_instructions.py; this
script only targets external URLs. Network access is explicit: by default the
script only extracts and reports URLs, and --check performs the requests.

Usage:
    python scripts/check_links.py [paths ...] [--check] [--strict] [--timeout S]
Exit codes: 0 ok/report-only, 1 --strict with broken links, 2 malformed input.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import pathlib
import re
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_PATHS = ("README.md", "docs", "skills")

# [text](url) plus bare autolinks <https://...>; URLs are trimmed of titles.
_INLINE = re.compile(r"\[[^\]]*\]\((https?://[^)\s]+)")
_BARE = re.compile(r"<(https?://[^>\s]+)>")
_TRAIL = ".,;:!?'\""


def is_ok(status: int) -> bool:
    """2xx/3xx are alive; 429 means rate limited, not dead."""
    return 200 <= status < 400 or status == 429


def extract_links(text: str) -> list[str]:
    urls = _INLINE.findall(text) + _BARE.findall(text)
    seen: dict[str, None] = {}
    for url in urls:
        url = url.rstrip(_TRAIL)
        seen.setdefault(url, None)
    return list(seen)


def markdown_files(paths) -> list[pathlib.Path]:
    out: list[pathlib.Path] = []
    for raw in paths:
        p = pathlib.Path(raw)
        if not p.is_absolute():
            p = ROOT / p
        if p.is_dir():
            out.extend(sorted(q for q in p.rglob("*.md") if q.is_file()))
        elif p.is_file():
            out.append(p)
        else:
            raise FileNotFoundError(f"path not found: {raw}")
    return out


def fetch_status(url: str, timeout: float = 10.0) -> int:
    """Return the HTTP status for url; network errors map to 0 with no raise."""
    req = urllib.request.Request(url, method="HEAD",
                                 headers={"User-Agent": "axiom-link-check"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
            return int(resp.status)
    except urllib.error.HTTPError as exc:
        # Some servers reject HEAD; retry once with GET before believing it.
        if exc.code in (403, 405):
            try:
                req = urllib.request.Request(
                    url, headers={"User-Agent": "axiom-link-check"})
                with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
                    return int(resp.status)
            except urllib.error.HTTPError as exc2:
                return int(exc2.code)
            except (urllib.error.URLError, OSError, ValueError):
                return 0
        return int(exc.code)
    except (urllib.error.URLError, OSError, ValueError):
        return 0


def check(urls: list[str], fetch=fetch_status, timeout: float = 10.0) -> dict[str, int]:
    """Check unique urls concurrently; returns {url: status} preserving input order."""
    results: dict[str, int] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(fetch, url, timeout): url for url in urls}
        for fut in concurrent.futures.as_completed(futures):
            url = futures[fut]
            try:
                results[url] = int(fut.result())
            except Exception:  # a broken fetcher must not hide other results
                results[url] = 0
    return {url: results.get(url, 0) for url in urls}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*", default=list(DEFAULT_PATHS))
    ap.add_argument("--check", action="store_true",
                    help="perform HTTP requests (network access)")
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 when a checked link is broken")
    ap.add_argument("--timeout", type=float, default=10.0)
    args = ap.parse_args(argv)
    try:
        files = markdown_files(args.paths)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    urls: list[str] = []
    for path in files:
        for url in extract_links(path.read_text(encoding="utf-8", errors="replace")):
            if url not in urls:
                urls.append(url)
    print(f"files: {len(files)}  unique external links: {len(urls)}")
    if not args.check:
        for url in urls:
            print(url)
        return 0
    statuses = check(urls, timeout=args.timeout)
    broken = [u for u, s in statuses.items() if not is_ok(s)]
    for url, status in statuses.items():
        print(f"{status or 'ERR':>3}  {url}")
    print(f"checked: {len(statuses)}  broken: {len(broken)}")
    if broken and args.strict:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
