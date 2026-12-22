"""Tests for reproducibility-statement: cff_tool.py (CITATION.cff make/validate, offline)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
from common import SKILLS_DIR

SKILL = SKILLS_DIR / "reproducibility-statement"
CFF = SKILL / "scripts" / "cff_tool.py"
META = {
    "title": "My Research Software",
    "authors": [
        {"family": "Doe", "given": "Jane", "orcid": "0000-0002-1825-0097", "affiliation": "Example University"},
        {"name": "Example Lab"},
    ],
    "version": "1.2.0",
    "date_released": "2026-12-01",
    "doi": "10.5281/zenodo.123456",
    "license": "MIT",
    "repository_code": "https://github.com/example/repo",
    "keywords": ["reproducibility", "stats"],
}


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CFF), *args], capture_output=True, text=True, encoding="utf-8", timeout=60
    )


def make(tmp: Path, meta: dict) -> subprocess.CompletedProcess:
    m = tmp / "meta.json"
    m.write_text(json.dumps(meta), encoding="utf-8")
    return run("make", str(m), "--out", str(tmp / "CITATION.cff"))


def test_make_then_validate_roundtrip(tmp_path: Path):
    r = make(tmp_path, META)
    assert r.returncode == 0, r.stderr
    text = (tmp_path / "CITATION.cff").read_text(encoding="utf-8")
    assert 'cff-version: "1.2.0"' in text and '- family-names: "Doe"' in text
    assert 'orcid: "https://orcid.org/0000-0002-1825-0097"' in text and '- name: "Example Lab"' in text
    v = run("validate", str(tmp_path / "CITATION.cff"), "--require-doi", "--require-version", "--json", "-")
    rep = json.loads(v.stdout)
    assert v.returncode == 0 and rep["ok"]
    assert {f["code"] for f in rep["findings"]} <= {"license-unchecked"}


@pytest.mark.parametrize(
    "change",
    [
        {"title": ""},
        {"authors": []},
        {"doi": "https://doi.org/10.1/x"},
        {"date_released": "2026-13-45"},
        {"title": "TODO name"},
        {"authors": [{"family": "Doe", "orcid": "0000-0002-1825-0098"}]},
        {"authors": ["Jane Doe"]},
        {"authors": "Jane Doe"},
        {"authors": [{"given": "Jane"}]},
    ],
)
def test_make_refuses_invalid_metadata(tmp_path: Path, change: dict):
    r = make(tmp_path, {**META, **change})
    assert r.returncode == 1 and not (tmp_path / "CITATION.cff").exists()


def test_validate_handwritten_file_errors(tmp_path: Path):
    f = tmp_path / "CITATION.cff"
    f.write_text(
        "cff-version: 1.1.0\ntitle: x\nauthors:\n  - given-names: Jane\ndate-released: 2026-02-30\n"
        "doi: https://doi.org/10.5281/z\nlicense: not an id\n",
        encoding="utf-8",
    )
    r = run("validate", str(f), "--json", "-")
    codes = {x["code"] for x in json.loads(r.stdout)["findings"]}
    assert r.returncode == 1
    assert {"missing-required", "cff-version", "bad-author", "bad-date", "bad-doi", "bad-license"} <= codes


def test_validate_minimal_example_from_guide(tmp_path: Path):
    f = tmp_path / "CITATION.cff"
    f.write_text(
        "authors:\n  - family-names: Druskat\n    given-names: Stephan\ncff-version: 1.2.0\n"
        'message: "If you use this software, please cite it using these metadata."\ntitle: "My Research Software"\n',
        encoding="utf-8",
    )
    assert run("validate", str(f)).returncode == 0
    assert run("validate", str(f), "--require-doi").returncode == 1


def test_missing_files_exit_2(tmp_path: Path):
    assert run("validate", str(tmp_path / "none.cff")).returncode == 2
    assert run("make", str(tmp_path / "none.json")).returncode == 2
