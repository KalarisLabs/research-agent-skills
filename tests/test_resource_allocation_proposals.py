"""Offline tests for su_budget.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "resource-allocation-proposals" / "scripts" / "su_budget.py"

HPC = {
    "mode": "hpc",
    "resource": "test",
    "charge_factor": {"value": 1.0, "unit": "SU/core-hour", "source": "policy page"},
    "benchmarks": [{"label": "n1", "cores": 128, "wall_hours": 10.0}, {"label": "n2", "cores": 256, "wall_hours": 5.5}],
    "production": {"runs": 100, "cores": 256, "wall_hours_per_run": 5.5, "benchmark_label": "n2"},
    "margin": {"value": 0.2, "source": "queue variability"},
    "stated_total_su": 168960,
}


def run(tmp: Path, d: dict, *extra: str) -> subprocess.CompletedProcess:
    p = tmp / "r.json"
    p.write_text(json.dumps(d), encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(p), *extra], capture_output=True, text=True, encoding="utf-8", timeout=30
    )


def test_hpc_pass(tmp_path: Path):
    r = run(tmp_path, HPC, "--json")
    assert r.returncode == 0, r.stdout
    out = json.loads(r.stdout)
    assert out["production_core_hours"] == 140800.0 and out["total_su"] == 168960.0
    assert out["benchmarks"][1]["efficiency_vs_smallest"] == round(1280 / 1408, 3)


def test_hpc_no_source_for_charge_factor(tmp_path: Path):
    d = json.loads(json.dumps(HPC))
    d["charge_factor"].pop("source")
    assert run(tmp_path, d).returncode == 1


def test_hpc_production_untied_or_extrapolated(tmp_path: Path):
    d = json.loads(json.dumps(HPC))
    d["production"]["benchmark_label"] = "missing"
    assert run(tmp_path, d).returncode == 1
    d = json.loads(json.dumps(HPC))
    d["production"]["cores"] = 1024
    r = run(tmp_path, d)
    assert r.returncode == 1 and "extrapolating" in r.stdout


def test_hpc_stated_mismatch(tmp_path: Path):
    d = json.loads(json.dumps(HPC))
    d["stated_total_su"] = 500000
    assert run(tmp_path, d).returncode == 1


def test_telescope(tmp_path: Path):
    d = {
        "mode": "telescope",
        "targets": [{"name": "A", "exposure_s": 3000, "overhead_s": 600, "visits": 2, "etc_run_id": "E1"}],
        "stated_total_hours": 2.0,
    }
    assert run(tmp_path, d).returncode == 0
    d["targets"][0].pop("etc_run_id")
    assert run(tmp_path, d).returncode == 1


def test_bad_input(tmp_path: Path):
    assert run(tmp_path, {"mode": "x"}).returncode == 2
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / "none.json")], capture_output=True, text=True)
    assert r.returncode == 2
