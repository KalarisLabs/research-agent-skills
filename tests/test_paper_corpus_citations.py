"""Offline tests for skills/paper-corpus-rag/scripts/check_citations.py."""

from __future__ import annotations

import json
import subprocess
import sys

from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "paper-corpus-rag" / "scripts" / "check_citations.py"
PAPER = ("<!-- page: 1 -->\nIntro text here.\n<!-- page: 2 -->\nMethods.\n"
         "<!-- page: 3 -->\nExpected calibration error rose from 2.1% to 4.3% with larger batches.\n")


def run(tmp_path, answer, corpus_name="calib.md"):
    corpus = tmp_path / "md"
    corpus.mkdir()
    (corpus / corpus_name).write_text(PAPER, encoding="utf-8")
    a = tmp_path / "answer.md"
    a.write_text(answer, encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT), str(a), "--corpus", str(corpus), "--json"],
                       capture_output=True, text=True, encoding="utf-8", timeout=60)
    return r.returncode, json.loads(r.stdout) if r.stdout.strip().startswith("{") else r.stderr


def kinds(out):
    return {p["kind"] for p in out["problems"]}


def test_valid_citation_and_quote_pass(tmp_path):
    code, out = run(tmp_path, 'Larger batches hurt: "rose from 2.1% to 4.3% with larger batches" [calib.md p.3].')
    assert code == 0 and out["status"] == "PASS" and out["citations"] == 1


def test_missing_page_fails(tmp_path):
    code, out = run(tmp_path, "Batch size matters [calib.md p.9].")
    assert code == 1 and "page-not-found" in kinds(out)


def test_missing_file_fails(tmp_path):
    code, out = run(tmp_path, "Batch size matters [other.md p.1].")
    assert code == 1 and "file-not-found" in kinds(out)


def test_invented_quote_fails(tmp_path):
    code, out = run(tmp_path, 'It says "calibration error fell sharply under label smoothing" [calib.md p.3].')
    assert code == 1 and "quote-not-found" in kinds(out)


def test_uncited_numeric_claim_fails(tmp_path):
    code, out = run(tmp_path, "Error rose by 4.2 points in the largest setting. Other text [calib.md p.1].")
    assert code == 1 and "uncited-claim" in kinds(out)


def test_no_citations_fails_and_usage_error(tmp_path):
    code, out = run(tmp_path, "No citations here at all.")
    assert code == 1 and "no-citations" in kinds(out)
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / "x.md"), "--corpus", str(tmp_path / "nodir")],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 2
