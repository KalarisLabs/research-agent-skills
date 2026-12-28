"""Offline tests for timeline_check.py."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "thesis-proposal" / "scripts" / "timeline_check.py"

PLAN = {
    "aims": ["A1", "A2"],
    "milestones": [
        {"id": "M1", "name": "Proposal defense", "start": "2027-03-01", "end": "2027-03-01"},
        {"id": "M2", "name": "Ch1", "start": "2027-04-01", "end": "2027-09-30", "covers": ["A1"]},
        {"id": "M3", "name": "Ch2", "start": "2027-10-01", "end": "2028-03-31", "covers": ["A2"]},
        {"id": "M4", "name": "Final defense", "start": "2028-10-01", "end": "2028-10-01"},
    ],
    "depends_on": [["M1", "M2"], ["M2", "M3"]],
    "rules": [
        {
            "rule": "gap between proposal and final defense",
            "before": "M1",
            "after": "M4",
            "min_gap_days": 180,
            "source": "handbook 4.2",
            "quote": "The final defense may take place no sooner than six months after the proposal.",
        }
    ],
}


def run(tmp: Path, plan: dict) -> subprocess.CompletedProcess:
    p = tmp / "p.json"
    p.write_text(json.dumps(plan), encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(p)], capture_output=True, text=True, encoding="utf-8", timeout=30
    )


def test_pass(tmp_path: Path):
    assert run(tmp_path, PLAN).returncode == 0


def test_dependency_and_gap_and_coverage(tmp_path: Path):
    p = copy.deepcopy(PLAN)
    p["milestones"][2]["start"] = "2027-09-01"
    r = run(tmp_path, p)
    assert r.returncode == 1 and "depends on M2" in r.stdout
    p = copy.deepcopy(PLAN)
    p["milestones"][3]["start"] = p["milestones"][3]["end"] = "2027-05-01"
    assert "gap" in run(tmp_path, p).stdout
    p = copy.deepcopy(PLAN)
    p["aims"].append("A3")
    assert "A3" in run(tmp_path, p).stdout


def test_rule_needs_quote(tmp_path: Path):
    p = copy.deepcopy(PLAN)
    p["rules"][0]["quote"] = ""
    r = run(tmp_path, p)
    assert r.returncode == 1 and "verbatim quote" in r.stdout


def test_bad_input(tmp_path: Path):
    p = tmp_path / "x.json"
    p.write_text("not json", encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT), str(p)], capture_output=True, text=True)
    assert r.returncode == 2
    assert run(tmp_path, {"milestones": [{"id": "M1", "start": "x", "end": "y"}]}).returncode == 1


def test_non_utf8_input(tmp_path: Path):
    p = tmp_path / "latin.json"
    p.write_bytes(b'{"note": "r\xe9sum\xe9"}\n')
    r = subprocess.run([sys.executable, str(SCRIPT), str(p)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 2
    assert "latin.json" in r.stderr and "not UTF-8" in r.stderr
    assert "Traceback" not in r.stderr
