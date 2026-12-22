"""Tests for skills/mixed-effects-models scripts against the lme4 sleepstudy reference output.

Reference (lme4 vignette 'Fitting Linear Mixed-Effects Models using lme4', verified 2026-12-22):
https://cran.r-project.org/web/packages/lme4/vignettes/lmer.pdf
Data: Rdatasets lme4/sleepstudy (tests/fixtures/sleepstudy.csv).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
from common import SKILLS_DIR

SCRIPTS = SKILLS_DIR / "mixed-effects-models" / "scripts"
SLEEP = Path(__file__).parent / "fixtures" / "sleepstudy.csv"


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)], capture_output=True, text=True)


def test_check_design_sleepstudy():
    p = run("check_design.py", SLEEP, "--group", "Subject", "--predictors", "Days", "--json")
    assert p.returncode == 0, p.stderr
    r = json.loads(p.stdout)
    assert r["groups"]["Subject"]["levels"] == 18 and r["groups"]["Subject"]["min"] == 10
    assert r["predictors"]["Days"]["kind"] == "within-group"


def test_check_design_flags_single_level(tmp_path):
    f = tmp_path / "d.csv"
    f.write_text("g,x\na,1\na,2\na,3\n")
    p = run("check_design.py", f, "--group", "g", "--json")
    assert p.returncode == 1 and "only 1 level" in p.stdout


def test_check_design_between_only_predictor_and_few_levels(tmp_path):
    f = tmp_path / "d.csv"
    f.write_text("g,x\na,1\na,1\nb,2\nb,2\n")
    r = json.loads(run("check_design.py", f, "--group", "g", "--predictors", "x", "--json").stdout)
    assert r["predictors"]["x"]["kind"] == "between-group only"
    assert any("levels < 5" in w for w in r["warnings"])


def test_check_design_nested_vs_crossed(tmp_path):
    f = tmp_path / "d.csv"
    f.write_text("school,class\ns1,c1\ns1,c2\ns2,c3\ns2,c4\n")
    r = json.loads(run("check_design.py", f, "--group", "school", "--group", "class", "--json").stdout)
    assert r["structure"].startswith("nested")


def test_check_design_missing_column_is_usage_error():
    assert run("check_design.py", SLEEP, "--group", "nope").returncode == 2


def test_fit_lmm_matches_lme4_vignette():
    pytest.importorskip("statsmodels")
    pytest.importorskip("pandas")
    p = run("fit_lmm.py", SLEEP, "--formula", "Reaction ~ Days", "--group", "Subject", "--re", "~Days", "--json")
    assert p.returncode == 0, p.stderr
    r = json.loads(p.stdout)
    assert r["fixed"]["Intercept"]["est"] == pytest.approx(251.41, abs=0.01)
    assert r["fixed"]["Intercept"]["se"] == pytest.approx(6.82, abs=0.01)
    assert r["fixed"]["Days"]["est"] == pytest.approx(10.47, abs=0.01)
    assert r["fixed"]["Days"]["se"] == pytest.approx(1.55, abs=0.01)
    assert r["random"]["variances"] == pytest.approx([612.1, 35.1], abs=0.1)
    assert r["residual_variance"] == pytest.approx(654.9, abs=0.1)
    assert r["random"]["corr"] == pytest.approx(0.07, abs=0.01)
    assert r["n_obs"] == 180 and r["n_groups"] == 18


def test_fit_lmm_bad_group_is_usage_error():
    pytest.importorskip("statsmodels")
    assert run("fit_lmm.py", SLEEP, "--formula", "Reaction ~ Days", "--group", "nope").returncode == 2
