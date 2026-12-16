"""Tests for scripts/monitor_upstream.py (offline, deterministic)."""
from __future__ import annotations

import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location(
        "monitor_upstream", ROOT / "scripts" / "monitor_upstream.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


mon = _load()


class FakeAPI:
    def __init__(self, heads=None, compares=None, releases=None):
        self.heads = heads or {}
        self.compares = compares or {}
        self.releases = releases or {}

    def branch_head(self, repo, ref):
        value = self.heads[repo]
        if isinstance(value, Exception):
            raise value
        return value

    def compare(self, repo, base, head):
        value = self.compares[repo]
        if isinstance(value, Exception):
            raise value
        return value

    def latest_release(self, repo):
        value = self.releases[repo]
        if isinstance(value, Exception):
            raise value
        return value


def _manifest(*sources):
    return {"sources": list(sources)}


FILE_SOURCE = {"id": "s1", "repo": "owner/one", "mode": "files",
               "ref": "main", "paths": ["skills/**"]}
REL_SOURCE = {"id": "s2", "repo": "owner/two", "mode": "release"}


def test_validate_manifest_rejects_bad_input():
    for bad in (
        {"sources": "x"},
        _manifest({"id": "a", "repo": "no-slash", "mode": "files", "paths": ["x"]}),
        _manifest({"id": "a", "repo": "o/r", "mode": "nope"}),
        _manifest({"id": "a", "repo": "o/r", "mode": "files", "paths": []}),
        _manifest({"id": "a", "repo": "o/r", "mode": "release"},
                  {"id": "a", "repo": "o/r", "mode": "release"}),
    ):
        try:
            mon.validate_manifest(bad)
        except ValueError:
            continue
        raise AssertionError("expected ValueError for %r" % (bad,))


def test_matches_prefix_and_glob():
    assert mon.matches("skills/foo/SKILL.md", ["skills/**"])
    assert mon.matches("skills/foo/SKILL.md", ["skills/"])
    assert mon.matches("skills/foo/SKILL.md", ["skills/foo/SKILL.md"])
    assert not mon.matches("docs/readme.md", ["skills/**"])
    assert not mon.matches("", ["skills/**"])


def test_unchanged_branch_is_no_change():
    api = FakeAPI(heads={"owner/one": "abc"})
    out = mon.run(_manifest(FILE_SOURCE), {"sources": {"s1": {"sha": "abc"}}}, api)
    assert out[0]["status"] == "no-change"


def test_relevant_change_is_reported():
    api = FakeAPI(
        heads={"owner/one": "def"},
        compares={"owner/one": {"status": "ahead", "total_commits": 3,
                                "files": [{"filename": "skills/a/SKILL.md"},
                                          {"filename": "README.md"}],
                                "truncated": False}})
    out = mon.run(_manifest(FILE_SOURCE), {"sources": {"s1": {"sha": "abc"}}}, api)
    assert out[0]["status"] == "changed"
    assert out[0]["files"] == ["skills/a/SKILL.md"]


def test_renamed_path_counts_when_previous_matches():
    api = FakeAPI(
        heads={"owner/one": "def"},
        compares={"owner/one": {"status": "ahead", "total_commits": 1,
                                "files": [{"filename": "docs/x.md",
                                           "previous_filename": "skills/x.md"}],
                                "truncated": False}})
    out = mon.run(_manifest(FILE_SOURCE), {"sources": {"s1": {"sha": "abc"}}}, api)
    assert out[0]["status"] == "changed"


def test_irrelevant_change_advances_head_without_noise():
    api = FakeAPI(
        heads={"owner/one": "def"},
        compares={"owner/one": {"status": "ahead", "total_commits": 1,
                                "files": [{"filename": "README.md"}],
                                "truncated": False}})
    out = mon.run(_manifest(FILE_SOURCE), {"sources": {"s1": {"sha": "abc"}}}, api)
    assert out[0]["status"] == "no-relevant-change"
    assert out[0]["head"] == "def"


def test_incomplete_comparisons_are_review_needed():
    baseline = {"sources": {"s1": {"sha": "abc"}}}
    cases = [
        FakeAPI(heads={"owner/one": "def"},
                compares={"owner/one": {"status": "ahead", "total_commits": 1,
                                        "files": [], "truncated": True}}),
        FakeAPI(heads={"owner/one": "def"},
                compares={"owner/one": {"status": "diverged", "total_commits": 1,
                                        "files": [], "truncated": False}}),
        FakeAPI(heads={"owner/one": "def"},
                compares={"owner/one": RuntimeError("boom")}),
        FakeAPI(heads={"owner/one": RuntimeError("offline")}),
    ]
    for api in cases:
        out = mon.run(_manifest(FILE_SOURCE), baseline, api)
        assert out[0]["status"] == "review-needed", out


def test_too_many_commits_is_review_needed():
    api = FakeAPI(
        heads={"owner/one": "def"},
        compares={"owner/one": {"status": "ahead", "total_commits": mon.MAX_COMMITS + 1,
                                "files": [{"filename": "skills/a/SKILL.md"}],
                                "truncated": False}})
    out = mon.run(_manifest(FILE_SOURCE), {"sources": {"s1": {"sha": "abc"}}}, api)
    assert out[0]["status"] == "review-needed"


def test_missing_baseline_is_new():
    api = FakeAPI(heads={"owner/one": "abc"}, releases={"owner/two": "v1"})
    out = mon.run(_manifest(FILE_SOURCE, REL_SOURCE), {}, api)
    assert [r["status"] for r in out] == ["new", "new"]


def test_release_mode_change_and_error():
    out = mon.run(_manifest(REL_SOURCE),
                  {"sources": {"s2": {"release": "v1"}}},
                  FakeAPI(releases={"owner/two": "v2"}))
    assert out[0]["status"] == "changed"
    out = mon.run(_manifest(REL_SOURCE),
                  {"sources": {"s2": {"release": "v1"}}},
                  FakeAPI(releases={"owner/two": RuntimeError("boom")}))
    assert out[0]["status"] == "review-needed"


def test_sanitize_and_render():
    dirty = "bad`|[]<> " + chr(7) + "x" * 400
    clean = mon.sanitize(dirty)
    assert len(clean) <= mon.SANITIZE_LIMIT
    for ch in "`|[]<>" + chr(7):
        assert ch not in clean
    report = mon.render_report([
        {"id": "s1", "status": "changed", "reason": "x", "files": ["a"] * 7,
         "head": "h", "release": None}])
    assert "Needs review: s1" in report
    assert "(+2)" in report
