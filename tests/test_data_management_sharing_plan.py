"""Offline tests for dms_check.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

SK = SKILLS_DIR / "data-management-sharing-plan"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SK / "scripts" / "dms_check.py"), *args], capture_output=True,
                          text=True, encoding="utf-8", timeout=30)


def test_nih_example_passes():
    r = run(str(SK / "assets" / "nih_plan.example.json"), "--funder", "nih", "--json")
    assert r.returncode == 0, r.stdout
    assert json.loads(r.stdout)["spec_verified"] == "2026-12-22"


def test_nih_no_answer_needs_limitations(tmp_path: Path):
    plan = json.loads((SK / "assets" / "nih_plan.example.json").read_text(encoding="utf-8"))
    plan["answers"]["2"] = "No"
    p = tmp_path / "p.json"
    p.write_text(json.dumps(plan), encoding="utf-8")
    assert run(str(p), "--funder", "nih").returncode == 1
    plan["limitations"] = "word " * 301
    p.write_text(json.dumps(plan), encoding="utf-8")
    r = run(str(p), "--funder", "nih")
    assert r.returncode == 1 and "301" in r.stdout


def test_nih_invalid_answer_and_empty_repo(tmp_path: Path):
    plan = {"answers": {"1": "Maybe", "2": "Yes", "3": "Yes", "5": "Yes"},
            "data_table": [{"data_type": "x", "repository": ""}]}
    p = tmp_path / "p.json"
    p.write_text(json.dumps(plan), encoding="utf-8")
    r = run(str(p), "--funder", "nih")
    assert r.returncode == 1 and "Maybe" in r.stdout and "repository empty" in r.stdout


def test_nsf_placeholder_fails():
    r = run(str(SK / "assets" / "nsf_plan.example.json"), "--funder", "nsf")
    assert r.returncode == 1 and "placeholder" in r.stdout


def test_nsf_complete_passes(tmp_path: Path):
    plan = json.loads((SK / "assets" / "nsf_plan.example.json").read_text(encoding="utf-8"))
    plan["categories"][0]["where_shared"] = "Zenodo"
    p = tmp_path / "p.json"
    p.write_text(json.dumps(plan), encoding="utf-8")
    assert run(str(p), "--funder", "nsf").returncode == 0


def test_bad_input_exit_2(tmp_path: Path):
    assert run(str(tmp_path / "missing.json"), "--funder", "nih").returncode == 2


def test_human_data_without_access_controls_statement_fails(tmp_path: Path):
    plan = json.loads((SK / "assets" / "nih_plan.example.json").read_text(encoding="utf-8"))
    plan["answers"]["5"] = "Yes"
    plan["human_data_access_controls"] = ""
    p = tmp_path / "p.json"
    p.write_text(json.dumps(plan), encoding="utf-8")
    r = run(str(p), "--funder", "nih")
    assert r.returncode == 1 and "access controls" in r.stdout
    plan["human_data_access_controls"] = "Controlled access via dbGaP."
    p.write_text(json.dumps(plan), encoding="utf-8")
    assert run(str(p), "--funder", "nih").returncode == 0
