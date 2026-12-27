"""Tests for benchmarks/reference_audit/run.py (offline)."""

from __future__ import annotations

import importlib.util
import random
import urllib.error
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "benchmarks" / "reference_audit" / "run.py"
spec = importlib.util.spec_from_file_location("reference_audit", PATH)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def test_only_references_with_a_server_supplied_doi_are_sampled():
    paper = {"DOI": "10.21203/x", "posted": {"date-parts": [[2026, 9]]}, "reference": [
        {"DOI": "10.1/A ", "doi-asserted-by": "publisher"}, {"DOI": "10.1/b", "doi-asserted-by": "crossref"},
        {"unstructured": "no doi"}]}
    got = audit.pick_references([paper], 5, 10, random.Random(1))
    assert [(r["doi"], r["posted"]) for r in got] == [("10.1/a", "2026-09-01")]


def test_classify():
    ref = {"title": "Deep learning for proteins", "raw": ""}
    assert audit.classify(ref, None, False) == ["doi-does-not-resolve"]
    assert audit.classify(ref, None, True) == []
    assert audit.classify(ref, {"title": ["Deep learning for proteins: a review"]}, True) == []
    assert audit.classify(ref, {"title": ["Soil acidity in Norway"]}, True) == ["title-differs"]
    assert audit.classify({"title": "", "raw": ""}, {"title": ["Soil"]}, True) == []
    retracted = {"title": ["Deep learning for proteins"], "updated-by": [{"type": "retraction", "DOI": "10.1/r"}]}
    assert audit.classify(ref, retracted, True) == ["retracted"]
    corrected = {"title": ["Deep learning for proteins"], "updated-by": [{"type": "correction", "DOI": "10.1/c"}]}
    assert audit.classify(ref, corrected, True) == []
    withdrawn = {"title": ["Deep learning for proteins"], "updated-by": [{"type": "withdrawal", "DOI": "10.1/w"}]}
    assert audit.classify(ref, withdrawn, True) == ["retracted"]


def test_an_odd_number_of_references_is_split_without_losing_one(monkeypatch, capsys):
    def works(query):
        if "sample" not in query:
            return [{"DOI": d.removeprefix("doi:"), "title": ["T"]} for d in query["filter"].split(",")]
        prefix = query["filter"].split("prefix:")[1].split(",")[0]
        refs = [{"DOI": f"10.1/{prefix}-{i}", "doi-asserted-by": "publisher"} for i in range(5)]
        return [{"DOI": f"{prefix}/x", "posted": {"date-parts": [[2026, 9, 1]]}, "reference": refs}]
    monkeypatch.setattr(audit, "crossref", works)
    monkeypatch.setattr("sys.argv", ["run.py", "--refs", "3"])
    assert audit.main() == 0
    assert '"references": 2' in capsys.readouterr().out


def test_a_failed_lookup_makes_the_audit_fail(monkeypatch, capsys):
    refs = [{"DOI": "10.1/a", "doi-asserted-by": "publisher"}]
    monkeypatch.setattr(audit, "crossref", lambda q: [] if "sample" not in q else [
        {"DOI": q["filter"].split("prefix:")[1].split(",")[0] + "/x", "reference": refs}])
    monkeypatch.setattr(audit, "settle", lambda doi: (None, None))
    monkeypatch.setattr("sys.argv", ["run.py", "--refs", "2"])
    assert audit.main() == 1
    out = capsys.readouterr()
    assert '"undecided": 1' in out.out and "lookups failed" in out.err


def test_one_malformed_doi_does_not_lose_the_rest_of_its_batch(monkeypatch):
    def works(query):
        dois = [d.removeprefix("doi:") for d in query["filter"].split(",")]
        if "10.1000/" in dois:
            raise urllib.error.HTTPError("u", 400, "Bad Request", None, None)
        return [{"DOI": d} for d in dois]
    monkeypatch.setattr(audit, "crossref", works)
    good = [f"10.1000/{i}" for i in range(6)]
    assert sorted(audit.fetch_records([*good[:3], "10.1000/", *good[3:]])) == good
