"""Tests for skills/bayesian-workflow-stan/scripts/diagnostics_gate.py.

The R-hat/ESS implementation is checked against analytic results: iid draws give ESS close to the draw count, and an AR(1)
chain with autocorrelation rho has ESS close to S*(1-rho)/(1+rho). Chains with different means must fail R-hat.
"""

from __future__ import annotations

import importlib.util
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import pytest
from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "bayesian-workflow-stan" / "scripts" / "diagnostics_gate.py"
spec = importlib.util.spec_from_file_location("diagnostics_gate", SCRIPT)
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)


def ar1(rho, n=1000, chains=4, seed=1, shift=0.0):
    r = random.Random(seed)
    out = []
    for k in range(chains):
        x, c = r.gauss(0, 1), []
        for _ in range(n):
            x = rho * x + math.sqrt(1 - rho * rho) * r.gauss(0, 1)
            c.append(x + shift * k)
        out.append(c)
    return out


def test_iid_rhat_and_ess():
    ch = ar1(0.0)
    assert g.rhat(ch) == pytest.approx(1.0, abs=0.01)
    assert g.ess_bulk(ch) == pytest.approx(4000, rel=0.15)


def test_autocorrelated_ess_matches_theory():
    ch = ar1(0.9)
    assert g.ess_bulk(ch) == pytest.approx(4000 * 0.1 / 1.9, rel=0.25)


def test_unmixed_chains_fail_rhat():
    assert g.rhat(ar1(0.0, shift=3.0)) > 1.1


def test_ebfmi_known_values():
    assert g.ebfmi([0.0, 1.0, 0.0, 1.0]) == pytest.approx(3.0 / 1.0)  # sum diff^2 = 3, sum dev^2 = 1


def write_chain(path, lp, theta, divergent=0, treedepth=3, energy=None, warmup=None):
    r = random.Random(len(theta))
    lines = [
        "# stan_version_major = 2",
        "# max_depth = 10",
        "lp__,accept_stat__,stepsize__,treedepth__,n_leapfrog__,divergent__,energy__,theta",
    ]
    for i, t in enumerate(theta):
        e = energy[i] if energy else r.gauss(0, 1)
        d = divergent if i == 0 else 0
        lines.append(f"{lp},0.9,0.5,{treedepth},7,{d},{e},{t}")
    lines.append("# Elapsed Time: 0.1 seconds")
    Path(path).write_text("\n".join(lines) + "\n")


def run(*paths, extra=()):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, paths), "--json", *extra], capture_output=True, text=True
    )


def test_gate_pass_and_fail(tmp_path):
    good = ar1(0.0, n=500, seed=7)
    files = []
    for i, c in enumerate(good):
        f = tmp_path / f"c{i}.csv"
        write_chain(f, -1.0, c)
        files.append(f)
    p = run(*files)
    assert p.returncode == 0, p.stdout
    assert json.loads(p.stdout)["divergences"] == 0
    bad = tmp_path / "bad.csv"
    write_chain(bad, -1.0, good[0], divergent=2, treedepth=10)
    p = run(files[1], files[2], files[3], bad)
    r = json.loads(p.stdout)
    assert p.returncode == 1
    assert r["divergences"] == 2 and r["treedepth_hits"] == 500
    assert any("divergent" in f for f in r["failures"])


def test_gate_flags_too_few_chains(tmp_path):
    f = tmp_path / "c.csv"
    write_chain(f, -1.0, ar1(0.0, n=500, chains=1)[0])
    p = run(f)
    assert p.returncode == 1 and "only 1 chains" in p.stdout


def test_gate_usage_errors(tmp_path):
    assert run(tmp_path / "missing.csv").returncode == 2
    f = tmp_path / "x.csv"
    f.write_text("a,b\n1,2\n")
    assert run(f).returncode == 2  # no sampler columns


TEMPLATE = SKILLS_DIR / "bayesian-workflow-stan" / "assets" / "run_cmdstanpy.py"


def test_template_help_needs_no_cmdstanpy():
    # cmdstanpy is imported after argument parsing, so --help works where CmdStan is not installed
    r = subprocess.run([sys.executable, str(TEMPLATE), "--help"], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0 and "--gate" in r.stdout and "--adapt-delta" in r.stdout


def test_copied_template_without_gate_stops_before_sampling(tmp_path):
    # Copied out of the skill, the template cannot find scripts/diagnostics_gate.py; it must say so before sampling
    copy = tmp_path / "run_cmdstanpy.py"
    copy.write_text(TEMPLATE.read_text(encoding="utf-8"), encoding="utf-8")
    r = subprocess.run([sys.executable, str(copy), "m.stan", "d.json"], capture_output=True, text=True, timeout=60)
    assert r.returncode == 2 and "--gate" in r.stderr and "cmdstanpy" not in r.stderr.lower()


def test_template_finds_gate_in_place_or_next_to_a_copy(tmp_path):
    spec_t = importlib.util.spec_from_file_location("run_cmdstanpy", TEMPLATE)
    t = importlib.util.module_from_spec(spec_t)
    spec_t.loader.exec_module(t)
    assert t.find_gate(None) == SCRIPT.resolve()
    assert t.find_gate(str(SCRIPT)) == SCRIPT
    assert t.find_gate(str(tmp_path / "missing.py")) is None


def test_template_gates_only_this_fits_csv_files():
    # out/ keeps earlier fits' CSVs; the gate must see only the current fit's files (CmdStanPy 2.x and 1.x)
    spec_t = importlib.util.spec_from_file_location("run_cmdstanpy", TEMPLATE)
    t = importlib.util.module_from_spec(spec_t)
    spec_t.loader.exec_module(t)

    class Fit2:
        csv_files = ["out/m-20270102_1.csv", "out/m-20270102_2.csv"]

    class RunSet:
        csv_files = [Path("out/m-20270101_1.csv")]

    class Fit1:
        runset = RunSet()

    assert t.fit_csv_files(Fit2()) == ["out/m-20270102_1.csv", "out/m-20270102_2.csv"]
    assert t.fit_csv_files(Fit1()) == [str(Path("out/m-20270101_1.csv"))]
