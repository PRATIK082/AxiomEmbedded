"""Tests for scripts/check_links.py (no network access)."""
from __future__ import annotations

import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_links  # noqa: E402


def test_extract_links_dedupes_and_trims():
    text = (
        "See [docs](https://example.com/a).\n"
        "Again ![img](https://example.com/a) and <https://example.com/b>\n"
        "[local](../README.md) is ignored.\n"
    )
    assert check_links.extract_links(text) == [
        "https://example.com/a", "https://example.com/b"]


def test_is_ok_accepts_alive_and_rate_limited():
    assert check_links.is_ok(200)
    assert check_links.is_ok(301)
    assert check_links.is_ok(429)
    assert not check_links.is_ok(404)
    assert not check_links.is_ok(0)


def test_check_uses_fetcher_and_preserves_order():
    calls = []

    def fake_fetch(url, timeout=10.0):
        calls.append((url, timeout))
        if url.endswith("boom"):
            raise RuntimeError("network down")
        return 404 if url.endswith("gone") else 200

    urls = ["https://x/ok", "https://x/gone", "https://x/boom"]
    result = check_links.check(urls, fetch=fake_fetch, timeout=3.0)
    assert list(result) == urls
    assert result == {"https://x/ok": 200, "https://x/gone": 404, "https://x/boom": 0}
    assert all(t == 3.0 for _, t in calls)


def test_markdown_files_collects_and_rejects(tmp_path):
    (tmp_path / "a.md").write_text("# a", encoding="utf-8")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.md").write_text("# b", encoding="utf-8")
    (sub / "c.txt").write_text("nope", encoding="utf-8")
    found = check_links.markdown_files([str(tmp_path)])
    assert [p.name for p in found] == ["a.md", "b.md"]
    with pytest.raises(FileNotFoundError):
        check_links.markdown_files([str(tmp_path / "missing")])


def test_main_report_only_never_networks(tmp_path, monkeypatch, capsys):
    md = tmp_path / "doc.md"
    md.write_text("[x](https://example.com/x)", encoding="utf-8")

    def forbidden(*_a, **_k):
        raise AssertionError("network used without --check")

    monkeypatch.setattr(check_links, "fetch_status", forbidden)
    assert check_links.main([str(md)]) == 0
    out = capsys.readouterr().out
    assert "https://example.com/x" in out


def test_main_strict_fails_on_broken_link(tmp_path, monkeypatch):
    md = tmp_path / "doc.md"
    md.write_text("[x](https://example.com/gone)", encoding="utf-8")
    monkeypatch.setattr(check_links, "fetch_status", lambda url, timeout=10.0: 404)
    assert check_links.main([str(md), "--check"]) == 0
    assert check_links.main([str(md), "--check", "--strict"]) == 1
