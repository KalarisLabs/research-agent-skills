"""Offline tests for skills/novelty-prior-art-check/scripts (no network)."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest
from common import SKILLS_DIR

SCRIPTS = SKILLS_DIR / "novelty-prior-art-check" / "scripts"


def _load(name: str):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def ss():
    return _load("search_sources")


@pytest.fixture(scope="module")
def om():
    return _load("overlap_matrix")


# ------------------------------------------------------------------ parsers
def test_openalex_parser_rebuilds_abstract_and_prefers_doi(ss):
    payload = {"meta": {"count": 42}, "results": [{
        "id": "https://openalex.org/W1", "doi": "https://doi.org/10.1/abc", "title": "A  title",
        "publication_year": 2020, "type": "article",
        "abstract_inverted_index": {"world": [1], "hello": [0]}}]}
    res, total = ss.parse_openalex(payload)
    assert total == 42
    assert res[0]["id"] == "10.1/abc" and res[0]["id_type"] == "doi"
    assert res[0]["snippet"] == "hello world" and res[0]["title"] == "A title"


def test_s2_parser_falls_back_to_arxiv_then_s2_id(ss):
    payload = {"total": 2, "data": [
        {"paperId": "a" * 40, "title": "x", "year": 2021, "externalIds": {"ArXiv": "2101.00001"}},
        {"paperId": "b" * 40, "title": "y", "year": None, "externalIds": {}}]}
    res, _ = ss.parse_s2(payload)
    assert [(r["id_type"], r["id"]) for r in res] == [("arxiv", "2101.00001"), ("s2", "b" * 40)]


ATOM_OK = """<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"
 xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/"><opensearch:totalResults>17</opensearch:totalResults>
<entry><id>http://arxiv.org/abs/1004.1590v2</id><title>Prion stability</title>
<published>2010-04-09T00:00:00Z</published><summary>Abstract text</summary></entry></feed>"""
ATOM_ERR = """<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom">
<entry><id>http://arxiv.org/api/errors</id><title>Error</title><summary>malformed id</summary></entry></feed>"""


def test_arxiv_parser_strips_version_and_reads_total(ss):
    res, total = ss.parse_arxiv(ATOM_OK)
    assert total == 17 and res[0]["id"] == "1004.1590" and res[0]["year"] == 2010


def test_arxiv_error_entry_raises(ss):
    with pytest.raises(ValueError):
        ss.parse_arxiv(ATOM_ERR)


def test_grant_and_trial_parsers(ss):
    rep, t1 = ss.parse_reporter({"meta": {"total": 5}, "results": [
        {"appl_id": 11381113, "project_num": "5R16GM159722-02", "project_title": "T", "fiscal_year": 2026,
         "organization": {"org_name": "U"}}]})
    nsf, t2 = ss.parse_nsf({"response": {"metadata": {"totalCount": 9}, "award": [
        {"id": "2425982", "title": "RUI", "startDate": "08/15/2024", "piFirstName": "M", "piLastName": "T"}]}})
    cor, t3 = ss.parse_cordis({"content": {"header": {"total": 29}, "hits": [
        {"source": {"contenttype": "project", "id": "706138", "title": "Prionomics", "startDate": "2016-03-01"}},
        {"source": {"contenttype": "result", "id": "1"}}]}})
    ct, t4 = ss.parse_ctgov({"totalCount": 1, "studies": [{"protocolSection": {
        "identificationModule": {"nctId": "NCT03944460", "briefTitle": "SAD"},
        "statusModule": {"overallStatus": "COMPLETED", "startDateStruct": {"date": "2018-04-09"}}}}]})
    assert (t1, t2, t3, t4) == (5, 9, 29, 1)
    assert rep[0]["id"] == "5R16GM159722-02" and rep[0]["url"].endswith("/11381113")
    assert nsf[0]["year"] == 2024 and nsf[0]["extra"]["pi"] == "M T"
    assert len(cor) == 1 and cor[0]["year"] == 2016
    assert ct[0]["id"] == "NCT03944460" and ct[0]["extra"]["status"] == "COMPLETED"


def test_lens_parser_builds_publication_number(ss):
    res, total = ss.parse_lens({"total": 1, "data": [{"lens_id": "000-111-222-333-444", "date_published": "2019-05-02",
        "biblio": {"publication_reference": {"jurisdiction": "US", "doc_number": "1234567", "kind": "B2"},
                   "invention_title": [{"text": "Method of X", "lang": "en"}]},
        "abstract": [{"text": "An abstract"}]}]})
    assert total == 1 and res[0]["id"] == "US1234567B2" and res[0]["title"] == "Method of X"


# ------------------------------------------------------------------ builders and run loop
def test_query_builders(ss):
    assert ss.arxiv_query('"graph neural" stability') == 'all:"graph neural" AND all:stability'
    assert ss.nsf_keyword("prion misfolding") == "prion AND misfolding"
    assert ss.nsf_keyword("prion OR scrapie") == "prion OR scrapie"


def test_lens_without_token_is_skipped_not_empty(ss, monkeypatch):
    monkeypatch.delenv("LENS_API_TOKEN", raising=False)
    row, res = ss.run_one("lens", "x", 5, None, 1)
    assert row["status"] == "skipped" and res == []


def test_network_error_is_logged_as_error(ss, monkeypatch):
    import urllib.error

    def boom(*a, **k):
        raise urllib.error.URLError("offline")

    monkeypatch.setattr(ss, "fetch", boom)
    row, _ = ss.run_one("openalex", "x", 5, None, 1)
    assert row["status"] == "error" and "offline" in row["error"]


def test_api_key_is_redacted(ss):
    assert "SECRET" not in ss._redact("https://api.openalex.org/works?search=x&api_key=SECRET")


def test_main_exit_codes_and_dedupe(ss, monkeypatch, tmp_path: Path):
    payload = {"meta": {"count": 1}, "results": [{"id": "https://openalex.org/W1", "doi": "https://doi.org/10.1/A",
                                                   "title": "t", "publication_year": 2020}]}
    monkeypatch.setattr(ss, "fetch", lambda *a, **k: payload)
    out = tmp_path / "hits.json"
    assert ss.main(["--query", "a", "--query", "b", "--sources", "openalex", "--no-cache", "--json", str(out)]) == 0
    rep = json.loads(out.read_text(encoding="utf-8"))
    assert rep["summary"]["unique_results"] == 1 and len(rep["results"][0]["found_by"]) == 2
    assert ss.main(["--query", "a", "--sources", "nope"]) == 2
    monkeypatch.delenv("LENS_API_TOKEN", raising=False)
    assert ss.main(["--query", "a", "--sources", "openalex,lens", "--no-cache"]) == 1


# ------------------------------------------------------------------ overlap matrix
IDEA = {"problem": "p", "method": "m", "data": "d", "claim": "c"}


def _report(n_queries: int, sources: list[str]) -> dict:
    return {"log": [{"source": s, "query": f"q{i}", "status": "ok"} for i in range(n_queries) for s in sources]}


def test_already_done_when_problem_method_claim_same(om):
    cand = {"id": "10.1000/x", "id_type": "doi", "title": "T", "evidence": "abstract",
            "problem": "same", "method": "same", "data": "partial", "claim": "same"}
    res = om.build({"idea": IDEA, "candidates": [cand]}, _report(6, ["openalex", "arxiv", "nsf"]), 6, 3)
    assert res["verdict"] == "already-done" and res["confidence"] == "high" and res["gate"]["passed"]


def test_no_candidates_needs_complete_log(om):
    thin = om.build({"idea": IDEA, "candidates": []}, _report(2, ["openalex"]), 6, 3)
    assert thin["verdict"] == "inconclusive" and not thin["gate"]["passed"]
    full = om.build({"idea": IDEA, "candidates": []}, _report(6, ["openalex", "arxiv", "nsf"]), 6, 3)
    assert full["verdict"] == "no-close-prior-work-found" and full["confidence"] == "medium"


def test_missing_report_fails_gate(om):
    res = om.build({"idea": IDEA, "candidates": []}, None, 6, 3)
    assert not res["gate"]["passed"] and any("search_report" in p for p in res["gate"]["problems"])


def test_malformed_id_and_title_only_evidence(om):
    cand = {"id": "not-a-doi", "id_type": "doi", "title": "T", "evidence": "title-only",
            "problem": "same", "method": "partial", "data": "unknown", "claim": "different"}
    res = om.build({"idea": IDEA, "candidates": [cand]}, _report(6, ["openalex", "arxiv", "nsf"]), 6, 3)
    assert not res["gate"]["passed"] and res["confidence"] == "low"


def test_ranking_and_cli(om, tmp_path: Path):
    (tmp_path / "hits.json").write_text(json.dumps(_report(6, ["openalex", "arxiv", "ctgov"])), encoding="utf-8")
    m = {"idea": IDEA, "search_report": "hits.json", "candidates": [
        {"id": "NCT03944460", "id_type": "nct", "title": "low", "evidence": "abstract",
         "problem": "partial", "method": "different", "data": "different", "claim": "different"},
        {"id": "2101.00001", "id_type": "arxiv", "title": "high", "evidence": "full-text",
         "problem": "same", "method": "same", "data": "different", "claim": "partial"}]}
    p = tmp_path / "matrix.json"
    p.write_text(json.dumps(m), encoding="utf-8")
    assert om.main([str(p), "--json", str(tmp_path / "o.json")]) == 0
    out = json.loads((tmp_path / "o.json").read_text(encoding="utf-8"))
    assert out["closest"]["title"] == "high" and out["verdict"] == "incremental"
    assert om.main([str(tmp_path / "missing.json")]) == 2


@pytest.mark.parametrize("payload", ['[{"id": 1}]', "3", '"text"', "null"])
def test_non_object_matrix_exits_2_without_traceback(om, tmp_path: Path, capsys, payload: str):
    p = tmp_path / "m.json"
    p.write_text(payload, encoding="utf-8")
    assert om.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert "expected a JSON object" in err and "Traceback" not in err


def test_non_object_search_report_exits_2(om, tmp_path: Path, capsys):
    (tmp_path / "hits.json").write_text("[]", encoding="utf-8")
    p = tmp_path / "m.json"
    p.write_text(json.dumps({"search_report": "hits.json"}), encoding="utf-8")
    assert om.main([str(p)]) == 2
    assert "expected a JSON object" in capsys.readouterr().err
