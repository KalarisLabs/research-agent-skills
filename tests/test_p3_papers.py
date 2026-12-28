"""Smoke tests for the p3-papers skills' scripts (offline, stdlib only)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

GOOD_TABLE = SKILLS_DIR / "registered-reports" / "assets" / "design_table_example.csv"

BAD_TABLE = """id,question,hypothesis,sampling_plan,analysis_plan,rationale,interpretation,theory
H1,Q?,X affects Y,enough people,looks at it,,If significant it is confirmed,
"""

SECTIONS = [
    "Summary",
    "Statement of need",
    "State of the field",
    "Software design",
    "Research impact statement",
    "AI usage disclosure",
    "Acknowledgements",
]


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SKILLS_DIR / script), *args], capture_output=True, text=True, encoding="utf-8", timeout=60
    )


def test_design_table_good():
    r = run("registered-reports/scripts/check_design_table.py", str(GOOD_TABLE), "--json")
    assert r.returncode == 0, r.stdout
    assert json.loads(r.stdout)["errors"] == 0


def test_design_table_bad(tmp_path: Path):
    p = tmp_path / "bad.csv"
    p.write_text(BAD_TABLE, encoding="utf-8")
    r = run("registered-reports/scripts/check_design_table.py", str(p), "--json")
    assert r.returncode == 1
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert {"no-direction", "sampling-no-number", "one-sided-interpretation", "empty-cell"} <= codes


def test_design_table_stage2_drift(tmp_path: Path):
    s1 = tmp_path / "s1.csv"
    s1.write_text(GOOD_TABLE.read_text(encoding="utf-8"), encoding="utf-8")
    s2 = tmp_path / "s2.csv"
    lines = GOOD_TABLE.read_text(encoding="utf-8").splitlines()
    s2.write_text(
        "\n".join([lines[0] + ",results"] + [ln + ",supported" for ln in lines[1:]]).replace("N = 120", "N = 90"),
        encoding="utf-8",
    )
    r = run("registered-reports/scripts/check_design_table.py", str(s2), "--stage", "2", "--stage1", str(s1), "--json")
    assert r.returncode == 1
    assert "changed-after-ipa" in {f["code"] for f in json.loads(r.stdout)["findings"]}


def test_design_table_usage_error():
    assert run("registered-reports/scripts/check_design_table.py", "missing.csv").returncode == 2


def _paper(
    words: int,
    drop: str | None = None,
    ai: str = "Claude Code 4.1 wrote the unit tests; the authors reviewed and validated all output.",
) -> str:
    body = "---\ntitle: 'x'\ntags:\n  - a\nauthors:\n  - name: A\naffiliations:\n  - name: U\ndate: 1 Jan 2026\nbibliography: paper.bib\n---\n\n"
    filler = "The package reads spectra and fits peaks for chemists [@smith2020]. " * 4
    per = max(1, words // 6)
    for s in SECTIONS:
        if s == drop:
            continue
        text = ai if s == "AI usage disclosure" else (" ".join(["word"] * per) + " " + filler)
        body += f"# {s}\n\n{text}\n\n"
    return body + "# References\n"


BIB = "@article{smith2020, title={T}, author={Smith, A}, year={2020}, doi={10.1/x}}\n"


def test_joss_pass_and_fail(tmp_path: Path):
    bib = tmp_path / "paper.bib"
    bib.write_text(BIB, encoding="utf-8")
    ok = tmp_path / "ok.md"
    ok.write_text(_paper(900), encoding="utf-8")
    r = run("data-and-software-papers/scripts/joss_check.py", str(ok), "--bib", str(bib), "--json")
    assert r.returncode == 0, r.stdout
    bad = tmp_path / "bad.md"
    bad.write_text(_paper(900, drop="State of the field", ai="Used AI."), encoding="utf-8")
    r = run("data-and-software-papers/scripts/joss_check.py", str(bad), "--bib", str(bib), "--json")
    assert r.returncode == 1
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert "missing-section" in codes and "ai-no-review" in codes


def test_joss_missing_cite_and_short(tmp_path: Path):
    bib = tmp_path / "paper.bib"
    bib.write_text("@article{other, title={T}}\n", encoding="utf-8")
    p = tmp_path / "p.md"
    p.write_text(_paper(100), encoding="utf-8")
    r = run("data-and-software-papers/scripts/joss_check.py", str(p), "--bib", str(bib), "--json")
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert r.returncode == 1 and {"too-short", "cite-not-in-bib"} <= codes


def test_joss_non_utf8_input(tmp_path: Path):
    bad_md = tmp_path / "latin.md"
    bad_md.write_bytes(b"Le r\xe9sum\xe9\n")
    r = run("data-and-software-papers/scripts/joss_check.py", str(bad_md))
    assert r.returncode == 2
    assert "latin.md" in r.stderr and "not UTF-8" in r.stderr
    assert "Traceback" not in r.stderr

    ok_md = tmp_path / "ok.md"
    ok_md.write_text(_paper(900), encoding="utf-8")
    bad_bib = tmp_path / "latin.bib"
    bad_bib.write_bytes(b"@article{a, title={R\xe9sum\xe9}}\n")
    r_bib = run("data-and-software-papers/scripts/joss_check.py", str(ok_md), "--bib", str(bad_bib))
    assert r_bib.returncode == 2
    assert "latin.bib" in r_bib.stderr and "not UTF-8" in r_bib.stderr
    assert "Traceback" not in r_bib.stderr


def test_inventory(tmp_path: Path):
    d = tmp_path / "ds"
    d.mkdir()
    (d / "a.csv").write_text("x\n1\n", encoding="utf-8")
    r = run("data-and-software-papers/scripts/inventory_from_repo.py", str(d), "--json")
    out = json.loads(r.stdout)
    assert r.returncode == 1 and out["files"] == 1 and len(out["rows"][0]["sha256"]) == 64
    (d / "LICENSE").write_text("MIT", encoding="utf-8")
    assert run("data-and-software-papers/scripts/inventory_from_repo.py", str(d)).returncode == 0
    assert run("data-and-software-papers/scripts/inventory_from_repo.py", str(d / "nope")).returncode == 2


PERSPECTIVE_MAP = SKILLS_DIR / "perspective-and-commentary" / "assets" / "argument_map_example.csv"


def test_argument_map_good():
    r = run("perspective-and-commentary/scripts/argument_map_check.py", str(PERSPECTIVE_MAP), "--json")
    assert r.returncode == 0, r.stdout


def test_argument_map_bad(tmp_path: Path):
    p = tmp_path / "m.csv"
    p.write_text(
        "id,kind,text,source,supports,status\n"
        "P0,position,We should do X. It is good. It is cheap. It is fast.,none,,verified\n"
        "P1,premise,Studies show it works.,none,P0,verified\n"
        "C1,counter,Critics might say no.,none,P0,verified\n",
        encoding="utf-8",
    )
    r = run("perspective-and-commentary/scripts/argument_map_check.py", str(p), "--json")
    assert r.returncode == 1
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert {"position-too-long", "invented-consensus", "premise-no-source", "counter-unanswered"} <= codes


def test_argument_map_usage_error():
    assert run("perspective-and-commentary/scripts/argument_map_check.py", "nope.csv").returncode == 2


BRIEF_OK = """# Key messages

Heat kills. The council should open cooling centres when the alert threshold is passed [S1].

# What the evidence shows

Cooling centres reduced visits to hospital in one study (Smith, 2020).

# Recommendations

1. The city council should open cooling centres when the alert threshold is passed [S1].
"""


def test_brief_check_pass(tmp_path: Path):
    p = tmp_path / "b.md"
    p.write_text(BRIEF_OK, encoding="utf-8")
    r = run("policy-brief/scripts/brief_check.py", str(p), "--mode", "advocacy", "--max-words", "300", "--json")
    assert r.returncode == 0, r.stdout


def test_brief_check_fails(tmp_path: Path):
    p = tmp_path / "b.md"
    p.write_text("# Context\n\nThe WHO says 40% of people are at risk. We recommend action.\n", encoding="utf-8")
    r = run("policy-brief/scripts/brief_check.py", str(p), "--mode", "impartial", "--json")
    assert r.returncode == 1
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert {"no-summary", "recommendation-language", "number-no-source"} <= codes
    assert run("policy-brief/scripts/brief_check.py", str(p), "--mode", "advocacy").returncode == 1


def test_brief_check_usage_error(tmp_path: Path):
    assert run("policy-brief/scripts/brief_check.py", str(tmp_path / "x.md"), "--mode", "impartial").returncode == 2
    assert run("policy-brief/scripts/brief_check.py", str(tmp_path / "x.md")).returncode == 2


HCI_OK = """# Abstract

We present a field study of nurses using a handover tool. Our contribution is an empirical understanding of users.

# Introduction

This understanding of users contributes design implications. We interviewed N = 14 participants recruited through
three hospitals. Participants gave informed consent and the study had ethics committee approval.

# Method

Our positionality: the authors have clinical and design backgrounds. We used inductive thematic coding.

# Limitations

Small sample.

# References

[1] Example.
"""


def test_hci_pass(tmp_path: Path):
    p = tmp_path / "p.md"
    p.write_text(HCI_OK, encoding="utf-8")
    r = run("hci-paper-writing/scripts/hci_check.py", str(p), "--qualitative", "--json")
    assert r.returncode == 0, r.stdout


def test_hci_fail(tmp_path: Path):
    p = tmp_path / "p.md"
    bad = HCI_OK.replace("# Abstract\n\n", "# Abstract\n\n" + "word " * 200 + "\n").replace("N = 14", "some")
    bad += "\nSee github.com/jdoe/tool. TODO\n"
    p.write_text(bad, encoding="utf-8")
    r = run("hci-paper-writing/scripts/hci_check.py", str(p), "--qualitative", "--json")
    assert r.returncode == 1
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert {"abstract-too-long", "no-participant-count", "anonymization", "placeholder"} <= codes
    assert run("hci-paper-writing/scripts/hci_check.py", str(tmp_path / "none.md")).returncode == 2


def test_hci_non_utf8_input(tmp_path: Path):
    f = tmp_path / "latin.md"
    f.write_bytes(b"Le r\xe9sum\xe9\n")
    r = run("hci-paper-writing/scripts/hci_check.py", str(f))
    assert r.returncode == 2
    assert "latin.md" in r.stderr and "not UTF-8" in r.stderr
    assert "Traceback" not in r.stderr


def test_search_log_roundtrip(tmp_path: Path):
    log = tmp_path / "log.jsonl"
    (tmp_path / "sources").mkdir()
    (tmp_path / "sources" / "a.json").write_text("{}", encoding="utf-8")
    base = ["literature-review/scripts/search_log.py"]
    r = run(
        *base,
        "add",
        str(log),
        "--database",
        "PubMed",
        "--query",
        '"x" AND "y"',
        "--date",
        "2026-12-01",
        "--n-results",
        "10",
        "--raw-file",
        "sources/a.json",
    )
    assert r.returncode == 0, r.stderr
    r = run(*base, "check", str(log), "--min-databases", "2", "--json")
    assert r.returncode == 1
    assert "too-few-databases" in {f["code"] for f in json.loads(r.stdout)["findings"]}
    run(
        *base,
        "add",
        str(log),
        "--database",
        "arXiv",
        "--query",
        "q",
        "--date",
        "2026-12-02",
        "--n-results",
        "5",
        "--raw-file",
        "sources/missing.json",
    )
    r = run(*base, "check", str(log), "--min-databases", "2", "--json")
    assert "raw-file-missing" in {f["code"] for f in json.loads(r.stdout)["findings"]}
    (tmp_path / "sources" / "missing.json").write_text("{}", encoding="utf-8")
    assert run(*base, "check", str(log), "--min-databases", "2").returncode == 0
    assert "| PubMed |" in run(*base, "table", str(log)).stdout


def test_search_log_usage_errors(tmp_path: Path):
    assert run("literature-review/scripts/search_log.py", "check", str(tmp_path / "none.jsonl")).returncode == 2
    assert (
        run(
            "literature-review/scripts/search_log.py",
            "add",
            str(tmp_path / "l"),
            "--database",
            "x",
            "--query",
            "q",
            "--date",
            "yesterday",
            "--n-results",
            "1",
        ).returncode
        == 2
    )
