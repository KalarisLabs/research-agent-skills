"""Tests for replication-package: rerun_check.py (offline; the 'master script' is a tiny Python file)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
from common import SKILLS_DIR

SKILL = SKILLS_DIR / "replication-package"
RERUN = SKILL / "scripts" / "rerun_check.py"

README = """# Replication package for X

## Overview
Text.
## Data Availability and Provenance Statements
All data are public.
## Dataset list
| Data file | Source |
|---|---|
| `data/in.csv` | collected by authors |
## Computational requirements
### Software Requirements
Python 3.13
## Description of programs/code
- `code/main.py` runs everything.
## Instructions to Replicators
Run `python code/main.py`.
## List of tables and programs
| Figure/Table | Program | Output file |
|---|---|---|
| Table 1 | `code/main.py` | `output/table1.csv` |
"""
MAIN = (
    "import pathlib\npathlib.Path('output').mkdir(exist_ok=True)\n"
    "pathlib.Path('output/table1.csv').write_text('term,est\\nx,0.5000000001\\n')\n"
)


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(RERUN), *args], capture_output=True, text=True, encoding="utf-8", timeout=120
    )


def make_pkg(root: Path, readme: str = README) -> Path:
    pkg = root / "pkg"
    (pkg / "code").mkdir(parents=True)
    (pkg / "data").mkdir()
    (pkg / "output").mkdir()
    (pkg / "README.md").write_text(readme, encoding="utf-8")
    (pkg / "LICENSE").write_text("MIT", encoding="utf-8")
    (pkg / "data" / "in.csv").write_text("a\n1\n", encoding="utf-8")
    (pkg / "code" / "main.py").write_text(MAIN, encoding="utf-8")
    (pkg / "output" / "table1.csv").write_text("term,est\nx,0.5\n", encoding="utf-8")
    return pkg


def test_complete_package_passes_static(tmp_path: Path):
    r = run(str(make_pkg(tmp_path)), "--json", "-")
    rep = json.loads(r.stdout)
    assert r.returncode == 0, r.stdout
    assert rep["static"]["master_scripts"] == ["code/main.py"]
    assert "code/main.py" in rep["static"]["listed_paths"] and "output/table1.csv" in rep["static"]["listed_paths"]


def test_missing_pieces_reported(tmp_path: Path):
    pkg = make_pkg(
        tmp_path, README.replace("## Dataset list", "## Misc").replace("`output/table1.csv`", "`output/gone.csv`")
    )
    (pkg / "LICENSE").unlink()
    (pkg / "code" / "main.py").rename(pkg / "code" / "analysis.py")
    r = run(str(pkg), "--json", "-")
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert r.returncode == 1
    assert {"missing-section", "no-license", "no-master-script", "listed-file-missing"} <= codes


def test_no_readme(tmp_path: Path):
    pkg = make_pkg(tmp_path)
    (pkg / "README.md").unlink()
    r = run(str(pkg), "--json", "-")
    assert r.returncode == 1 and "no-readme" in {f["code"] for f in json.loads(r.stdout)["findings"]}


def test_rerun_matches_within_tolerance(tmp_path: Path):
    pkg = make_pkg(tmp_path)
    ref = tmp_path / "ref" / "output"
    ref.mkdir(parents=True)
    (ref / "table1.csv").write_text("term,est\nx,0.5\n", encoding="utf-8")
    cmd = f'"{sys.executable}" code/main.py'
    r = run(str(pkg), "--run", cmd, "--expected-dir", str(tmp_path / "ref"), "--tol", "1e-6", "--json", "-")
    rep = json.loads(r.stdout)
    assert r.returncode == 0, r.stdout
    assert rep["rerun"]["comparisons"] == [{"path": "output/table1.csv", "result": "within_tolerance"}]
    # the original package folder is untouched (rerun happens in a temp copy)
    assert (pkg / "output" / "table1.csv").read_text(encoding="utf-8") == "term,est\nx,0.5\n"


def test_rerun_detects_difference(tmp_path: Path):
    pkg = make_pkg(tmp_path)
    ref = tmp_path / "ref" / "output"
    ref.mkdir(parents=True)
    (ref / "table1.csv").write_text("term,est\nx,0.9\n", encoding="utf-8")
    r = run(
        str(pkg), "--run", f'"{sys.executable}" code/main.py', "--expected-dir", str(tmp_path / "ref"), "--json", "-"
    )
    assert r.returncode == 1
    assert json.loads(r.stdout)["rerun"]["comparisons"][0]["result"] == "different"


def test_rerun_failures(tmp_path: Path):
    pkg = make_pkg(tmp_path)
    bad = run(str(pkg), "--run", f'"{sys.executable}" -c "raise SystemExit(3)"', "--json", "-")
    assert bad.returncode == 1 and json.loads(bad.stdout)["rerun"]["status"] == "command_failed"
    slow = run(
        str(pkg), "--run", f'"{sys.executable}" -c "import time; time.sleep(30)"', "--timeout", "1", "--json", "-"
    )
    assert slow.returncode == 1 and json.loads(slow.stdout)["rerun"]["status"] == "timeout"
    missing = run(str(pkg), "--run", "definitely-not-a-binary-xyz", "--json", "-")
    assert missing.returncode == 1 and json.loads(missing.stdout)["rerun"]["status"] == "cannot_start"


def test_missing_output_after_rerun(tmp_path: Path):
    pkg = make_pkg(tmp_path)
    ref = tmp_path / "ref"
    (ref / "output").mkdir(parents=True)
    (ref / "output" / "extra.csv").write_text("a\n1\n", encoding="utf-8")
    r = run(str(pkg), "--run", f'"{sys.executable}" code/main.py', "--expected-dir", str(ref), "--json", "-")
    assert r.returncode == 1 and json.loads(r.stdout)["rerun"]["comparisons"][0]["result"] == "missing"


@pytest.mark.parametrize("args", [["nope"], ["{pkg}", "--expected-dir", "{pkg}"]])
def test_bad_arguments(tmp_path: Path, args: list[str]):
    pkg = make_pkg(tmp_path)
    assert run(*[a.format(pkg=pkg) for a in args]).returncode == 2
