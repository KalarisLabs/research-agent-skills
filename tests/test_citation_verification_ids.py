"""Offline tests for PMID/arXiv resolution, title-prefix retraction and the gate contract (HTTP monkeypatched)."""

from __future__ import annotations

import importlib.util
import io
import json
import sys

import pytest
from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "citation-verification" / "scripts" / "verify_citations.py"
HTTP_PREFIX = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"

# Shapes observed on 2026-12-22 from the live APIs.
PUBMED_OK = {
    "result": {
        "uids": ["23193287"],
        "23193287": {
            "uid": "23193287",
            "pubdate": "2013 Jan",
            "source": "Nucleic Acids Res",
            "title": "GenBank.",
            "authors": [{"name": "Benson DA", "authtype": "Author"}],
            "pubtype": ["Journal Article"],
            "articleids": [
                {"idtype": "pubmed", "value": "23193287"},
                {"idtype": "doi", "value": "10.1093/nar/gks1195"},
            ],
        },
    }
}
PUBMED_RETRACTED = {
    "result": {
        "uids": ["1"],
        "1": {
            "uid": "1",
            "pubdate": "2026 Oct",
            "source": "Cureus",
            "title": "Prevalence of tandem spinal stenosis.",
            "authors": [{"name": "Ali MM"}],
            "pubtype": ["Journal Article", "Retracted Publication"],
            "articleids": [],
        },
    }
}
PUBMED_MISSING = {
    "result": {"uids": ["31553353"], "31553353": {"uid": "31553353", "error": "cannot get document summary"}}
}
ARXIV_OK = b"""<?xml version='1.0' encoding='UTF-8'?>
<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/abs/1706.03762v7</id>
<title>Attention Is All You Need</title><published>2017-06-12T17:57:34Z</published>
<author><name>Ashish Vaswani</name></author></entry></feed>"""
ARXIV_EMPTY = b"""<?xml version='1.0' encoding='UTF-8'?><feed xmlns="http://www.w3.org/2005/Atom"></feed>"""


@pytest.fixture(scope="module")
def vc():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("verify_citations_ids", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def route(vc, monkeypatch, payload):
    monkeypatch.setattr(vc, "http_json", lambda url, retries=3: payload if url.startswith(HTTP_PREFIX) else None)


def test_pmid_verified_and_suggests_doi(vc, monkeypatch):
    route(vc, monkeypatch, PUBMED_OK)
    res = vc.check_entry({"_key": "k", "pmid": "23193287", "title": "GenBank", "author": "Benson, D", "year": "2013"})
    assert res["status"] == "found-add-doi" and res["suggestion"]["doi"] == "10.1093/nar/gks1195"


def test_pmid_retracted_via_pubtype(vc, monkeypatch):
    route(vc, monkeypatch, PUBMED_RETRACTED)
    assert vc.check_entry({"_key": "k", "pmid": "1"})["status"] == "retracted"


def test_pmid_unknown_is_id_not_found(vc, monkeypatch):
    route(vc, monkeypatch, PUBMED_MISSING)
    res = vc.check_entry({"_key": "k", "pmid": "31553353", "title": "Invented title"})
    assert res["status"] == "id-not-found" and "PMID" in res["problems"][0]


def test_pmid_with_wrong_title_is_mismatch(vc, monkeypatch):
    route(vc, monkeypatch, PUBMED_OK)
    res = vc.check_entry({"_key": "k", "pmid": "23193287", "title": "Quantum gravity in six steps", "year": "2013"})
    assert res["status"] == "mismatch"


class FakeResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_arxiv_id_verified(vc, monkeypatch):
    monkeypatch.setattr(vc.urllib.request, "urlopen", lambda req, timeout=0: FakeResp(ARXIV_OK))
    res = vc.check_entry(
        {
            "_key": "k",
            "eprint": "1706.03762",
            "archiveprefix": "arXiv",
            "title": "Attention is all you need",
            "author": "Vaswani, A",
            "year": "2017",
        }
    )
    assert res["status"] == "verified"


def test_arxiv_id_unknown(vc, monkeypatch):
    monkeypatch.setattr(vc.urllib.request, "urlopen", lambda req, timeout=0: FakeResp(ARXIV_EMPTY))
    res = vc.check_entry({"_key": "k", "arxiv": "9999.99999", "title": "Whatever"})
    assert res["status"] == "id-not-found"


def test_non_arxiv_eprint_is_ignored(vc):
    assert not vc.ARXIV_ID.match("PMC12345") and vc.ARXIV_ID.match("hep-th/9901001v2")


def test_title_prefix_retraction_signal(vc):
    rec = {"DOI": "10.1/x", "title": ["RETRACTED: Something\n   <i>via</i> x"], "updated-by": []}
    notices = vc.crossref_notices(rec)
    assert notices == [{"type": "retraction", "doi": "", "source": "title-prefix"}]


def test_updated_by_shape_from_live_crossref(vc):
    rec = {
        "title": ["RETRACTED: X"],
        "updated-by": [
            {
                "DOI": "10.1177/17588359211061903",
                "type": "retraction",
                "label": "Retraction",
                "source": "retraction-watch",
            },
            {"DOI": "10.1177/17588359211061903", "type": "retraction", "label": "Retraction", "source": "publisher"},
        ],
    }
    got = vc.crossref_notices(rec)
    assert [n["source"] for n in got] == ["retraction-watch", "publisher"]  # no extra title-prefix duplicate


def test_gate_contract(vc, tmp_path):
    ok = vc.gate_report([{"key": "a", "status": "verified"}, {"key": "b", "status": "found-add-doi"}])
    assert ok["gate"] == "pass" and ok["checked"] == 2 and ok["schema_version"] == 1
    bad = vc.gate_report(
        [{"key": "a", "status": "verified"}, {"key": "b", "status": "error", "problems": ["rate limit"]}]
    )
    assert bad["gate"] == "fail" and bad["blocking"][0]["key"] == "b" and bad["counts"] == {"verified": 1, "error": 1}
    assert vc.gate_report([])["gate"] == "fail"


def test_cli_gate_file_and_exit_code(vc, monkeypatch, tmp_path):
    route(vc, monkeypatch, PUBMED_MISSING)
    gate = tmp_path / "gate.json"
    monkeypatch.setattr(sys, "argv", ["v", "--pmid", "31553353", "--gate", str(gate), "--delay", "0"])
    assert vc.main() == 1
    data = json.loads(gate.read_text())
    assert data["gate"] == "fail" and data["blocking"][0]["status"] == "id-not-found"
