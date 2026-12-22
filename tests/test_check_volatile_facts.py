"""Tests for tools/check_volatile_facts.py (network-free: fetching uses a fake getter)."""

from __future__ import annotations

import datetime as dt
import json
import sys
import urllib.error
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check_volatile_facts as cvf  # noqa: E402

TODAY = dt.date(2026, 12, 18)

GOOD = """\
facts:
  - key: nih.r01.research_strategy_pages
    value: "12"
    source: https://grants.nih.gov/policy/page-limits
    quote: "Research Strategy: 12 pages"
    verified: 2026-12-01
    expires: 2027-06-01
  - key: demo.rate_limit
    value: 10
    source: https://api.example.org/docs
    quote: "at most 10 requests per second"
    verified: '2026-11-01'
    expires: '2027-05-01'
"""


def write(tmp_path: Path, text: str, skill: str = "demo") -> Path:
    p = tmp_path / "skills" / skill / "references" / "facts.yaml"
    p.parent.mkdir(parents=True)
    p.write_text(text, encoding="utf-8")
    return p


def entry(**over) -> str:
    base = {"key": "a.b", "value": '"1"', "source": "https://example.org/x", "quote": '"some exact quote"',
            "verified": "2026-12-01", "expires": "2027-06-01"}
    base.update(over)
    body = "".join(f"    {k}: {v}\n" for k, v in base.items() if v is not None)
    return "facts:\n  - " + body.lstrip()


def kinds(problems):
    return {(p["level"], p["kind"]) for p in problems}


def test_valid_file_has_no_problems(tmp_path):
    problems, facts = cvf.check_file(write(tmp_path, GOOD), TODAY, 30)
    assert problems == []
    assert [f["key"] for f in facts] == ["nih.r01.research_strategy_pages", "demo.rate_limit"]


@pytest.mark.parametrize("over, why", [
    ({"quote": None}, "missing field"),
    ({"source": "http://example.org/x"}, "not https"),
    ({"source": "grants page"}, "not a URL"),
    ({"verified": "18/12/2026"}, "bad date"),
    ({"verified": "2027-01-01", "expires": "2027-06-01"}, "verified in the future"),
    ({"expires": "2026-11-01"}, "expires before verified"),
    ({"key": "Bad Key"}, "bad key"),
    ({"value": "[1, 2]"}, "non-scalar value"),
    ({"quote": '"short"'}, "quote too short"),
])
def test_malformed_entries_are_errors(tmp_path, over, why):
    problems, facts = cvf.check_file(write(tmp_path, entry(**over)), TODAY, 30)
    assert ("error", "malformed") in kinds(problems), why
    assert facts == []


@pytest.mark.parametrize("text", ["facts: {}\n", "- a\n", "facts:\n  - just a string\n", "facts: [\n"])
def test_malformed_files_are_errors(tmp_path, text):
    problems, _ = cvf.check_file(write(tmp_path, text), TODAY, 30)
    assert ("error", "malformed") in kinds(problems)


def test_duplicate_keys_are_errors(tmp_path):
    text = entry() + entry()[len("facts:\n"):]
    problems, _ = cvf.check_file(write(tmp_path, text), TODAY, 30)
    assert any(p["detail"] == "duplicate key in this file" for p in problems)


def test_expired_is_error_and_expiring_is_warning(tmp_path):
    expired, _ = cvf.check_file(write(tmp_path, entry(expires="2026-12-17")), TODAY, 30)
    assert kinds(expired) == {("error", "expired")}
    soon, facts = cvf.check_file(write(tmp_path, entry(expires="2027-01-10"), skill="b"), TODAY, 30)
    assert kinds(soon) == {("warning", "expiring")} and len(facts) == 1
    later, _ = cvf.check_file(write(tmp_path, entry(expires="2027-01-10"), skill="c"), TODAY, 10)
    assert later == []


def test_main_exit_codes_and_reports(tmp_path, capsys):
    good = write(tmp_path, GOOD).parent.parent
    assert cvf.main([str(good), "--today", "2026-12-18"]) == 0
    assert cvf.main([str(good), "--today", "2027-04-15"]) == 0  # a warning only
    assert cvf.main([str(good), "--today", "2027-04-15", "--fail-on-warn"]) == 1
    md, js = tmp_path / "r.md", tmp_path / "r.json"
    assert cvf.main([str(good), "--today", "2027-05-02", "--markdown", str(md), "--json", str(js)]) == 1
    assert "expired" in md.read_text(encoding="utf-8")
    assert "expired" in {p["kind"] for p in json.loads(js.read_text(encoding="utf-8"))["problems"]}
    with pytest.raises(SystemExit) as exc:
        cvf.main(["--today", "tomorrow"])
    assert exc.value.code == 2


def test_discover_defaults_to_every_skill(tmp_path, monkeypatch):
    write(tmp_path, GOOD, "one")
    write(tmp_path, GOOD, "two")
    monkeypatch.setattr(cvf, "SKILLS_DIR", tmp_path / "skills")
    assert [p.parent.parent.name for p in cvf.discover([])] == ["one", "two"]


def test_repository_facts_are_valid():
    """The offline gate CI runs: every committed facts.yaml is well formed and unexpired."""
    assert cvf.main([]) == 0


def test_host_allowlist_is_suffix_match():
    allowed = ["nih.gov", "crossref.org"]
    assert cvf.host_allowed("grants.nih.gov", allowed)
    assert cvf.host_allowed("crossref.org", allowed)
    assert not cvf.host_allowed("evilnih.gov", allowed)
    assert not cvf.host_allowed("example.com", allowed)


def test_normalise_folds_html_and_typography():
    page = "<p>Research&nbsp;Strategy:\n <b>12</b>&nbsp;pages</p><script>x()</script> it\u2019s"
    assert cvf.normalise("Research Strategy: 12 pages") in cvf.normalise(page)
    assert cvf.normalise("it's") in cvf.normalise(page)


def _facts(tmp_path):
    _, facts = cvf.check_file(write(tmp_path, GOOD), TODAY, 30)
    return facts


def test_fetch_reports_quote_status(tmp_path):
    pages = {"https://grants.nih.gov/policy/page-limits": ("text/html", "<li>Research Strategy: 12 pages</li>"),
             "https://api.example.org/docs": ("text/html", "Clients may send at most 20 requests per second.")}
    problems, results = cvf.fetch_facts(_facts(tmp_path), None, getter=lambda url: pages[url])
    assert [r["status"] for r in results] == ["ok", "quote-missing"]
    assert kinds(problems) == {("error", "quote-missing")}


def test_fetch_respects_allowlist_and_reports_skips(tmp_path):
    calls = []

    def getter(url):
        calls.append(url)
        return "text/html", "Research Strategy: 12 pages"

    problems, results = cvf.fetch_facts(_facts(tmp_path), ["nih.gov"], getter=getter)
    assert calls == ["https://grants.nih.gov/policy/page-limits"]
    assert [r["status"] for r in results] == ["ok", "skipped-domain"]
    assert kinds(problems) == {("warning", "skipped-domain")}


def test_fetch_failures_and_pdfs_are_warnings(tmp_path):
    def getter(url):
        if "nih" in url:
            raise urllib.error.URLError("timed out")
        return "application/pdf", "%PDF-1.7"

    problems, results = cvf.fetch_facts(_facts(tmp_path), None, getter=getter)
    assert [r["status"] for r in results] == ["fetch-failed", "unsupported-content"]
    assert {p["level"] for p in problems} == {"warning"}


def test_each_source_is_fetched_once(tmp_path):
    text = GOOD.replace("https://api.example.org/docs", "https://grants.nih.gov/policy/page-limits")
    _, facts = cvf.check_file(write(tmp_path, text), TODAY, 30)
    calls = []

    def getter(url):
        calls.append(url)
        return "text/html", "Research Strategy: 12 pages; at most 10 requests per second"

    cvf.fetch_facts(facts, None, getter=getter)
    assert len(calls) == 1
