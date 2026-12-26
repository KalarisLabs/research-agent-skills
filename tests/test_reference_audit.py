"""Tests for benchmarks/reference_audit/run.py (offline)."""

from __future__ import annotations

import importlib.util
import random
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
