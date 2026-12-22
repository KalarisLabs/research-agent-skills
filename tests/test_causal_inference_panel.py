"""Tests for skills/causal-inference-panel scripts.

chi2_sf is checked against the 5% critical values of the chi-square distribution (3.84 for 1 df, 5.99 for 2, 11.07 for 5)
and against scipy.stats.chi2.sf values computed on 2026-12-22 (1.0,10 -> 0.99982788; 30,10 -> 8.566412e-04).
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys

import pytest
from common import SKILLS_DIR

SCRIPTS = SKILLS_DIR / "causal-inference-panel" / "scripts"
spec = importlib.util.spec_from_file_location("pretrend_check", SCRIPTS / "pretrend_check.py")
pt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pt)


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)], capture_output=True, text=True)


@pytest.mark.parametrize(
    "x,k,p", [(3.84, 1, 0.05), (5.99, 2, 0.05), (11.07, 5, 0.05), (1.0, 10, 0.99982788), (30.0, 10, 8.566412e-4)]
)
def test_chi2_sf(x, k, p):
    assert pt.chi2_sf(x, k) == pytest.approx(p, rel=2e-3 if p == 0.05 else 1e-6)


def panel(tmp_path, spec_by_unit, periods=range(1, 7), name="p.csv"):
    lines = ["unit,year,treated"]
    for u, g in spec_by_unit.items():
        for t in periods:
            lines.append(f"{u},{t},{int(g is not None and t >= g)}")
    f = tmp_path / name
    f.write_text("\n".join(lines) + "\n")
    return f


def test_panel_staggered_with_never_treated(tmp_path):
    f = panel(tmp_path, {"a": 3, "b": 3, "c": 5, "d": 5, "e": None, "f": None})
    p = run("panel_check.py", f, "--unit", "unit", "--time", "year", "--treat", "treated", "--json")
    r = json.loads(p.stdout)
    assert p.returncode == 0 and r["timing"] == "staggered adoption"
    assert r["cohorts"] == {"3.0": 2, "5.0": 2} and r["never_treated"] == 2
    assert "avoid plain TWFE" in r["estimator_family"]


def test_panel_single_date_ok(tmp_path):
    f = panel(tmp_path, {"a": 4, "b": 4, "c": None})
    r = json.loads(run("panel_check.py", f, "--unit", "unit", "--time", "year", "--treat", "treated", "--json").stdout)
    assert r["timing"] == "single adoption date" and "classic" in r["estimator_family"]


def test_panel_blocking_problems(tmp_path):
    f = tmp_path / "d.csv"
    f.write_text("unit,year,treated\na,1,0\na,1,0\nb,1,0\nb,2,0\n")
    p = run("panel_check.py", f, "--unit", "unit", "--time", "year", "--treat", "treated", "--json")
    r = json.loads(p.stdout)
    assert (
        p.returncode == 1
        and any("duplicate" in m for m in r["problems"])
        and any("no treated" in m for m in r["problems"])
    )


def test_panel_non_absorbing_and_no_never_treated(tmp_path):
    f = tmp_path / "d.csv"
    f.write_text("unit,year,treated\na,1,0\na,2,1\na,3,0\nb,1,0\nb,2,0\nb,3,1\n")
    r = json.loads(run("panel_check.py", f, "--unit", "unit", "--time", "year", "--treat", "treated", "--json").stdout)
    assert "reverses" in r["estimator_family"] and any("never-treated" in w for w in r["warnings"])


def test_panel_usage_error(tmp_path):
    assert run("panel_check.py", tmp_path / "none.csv", "--unit", "u", "--time", "t", "--treat", "d").returncode == 2


def test_pretrend_flat_passes_and_drift_fails(tmp_path):
    flat = tmp_path / "flat.csv"
    flat.write_text("event_time,coef,se\n-3,0.05,0.1\n-2,-0.04,0.1\n-1,0,0\n0,0.5,0.1\n1,0.6,0.1\n")
    p = run("pretrend_check.py", flat)
    assert p.returncode == 0 and json.loads(p.stdout)["joint_test_is_approximate"] is True
    drift = tmp_path / "drift.csv"
    drift.write_text("event_time,coef,se\n-4,-0.6,0.1\n-3,-0.4,0.1\n-2,-0.2,0.1\n-1,0,0\n0,0.5,0.1\n")
    p = run("pretrend_check.py", drift)
    r = json.loads(p.stdout)
    assert (
        p.returncode == 1
        and r["pre_trend_slope"] == pytest.approx(0.2, abs=1e-9)
        and "does not establish" in r["caution"]
    )


def test_pretrend_exact_wald_with_vcov(tmp_path):
    f = tmp_path / "e.csv"
    f.write_text("event_time,coef,se\n-3,1.0,1.0\n-2,1.0,1.0\n0,0.5,0.1\n")
    v = tmp_path / "v.csv"
    v.write_text("1,0.5,0\n0.5,1,0\n0,0,0.01\n")
    r = json.loads(run("pretrend_check.py", f, "--vcov", v).stdout)
    # b'V^-1 b with V=[[1,.5],[.5,1]], b=(1,1): 1/(1-0.25) * (1+1-2*0.5*... ) = 4/3
    assert r["wald_chi2"] == pytest.approx(4 / 3, abs=1e-3) and r["joint_test_is_approximate"] is False


def test_pretrend_needs_two_pre_periods(tmp_path):
    f = tmp_path / "e.csv"
    f.write_text("event_time,coef,se\n-1,0,0\n0,1,0.1\n")
    assert run("pretrend_check.py", f).returncode == 2
