"""Tests for skills/statistical-power/scripts/power_cluster_sim.py.

Analytic reference: effect 0.4 SD, ICC 0.05, cluster size 20, 20 clusters/arm. The test on cluster means has
noncentrality delta/se with delta = 0.4/sqrt(icc + (1-icc)/n) and se = sqrt(2/m); power from the noncentral t
(scipy.stats.nct, df = 38, computed 2026-12-22) = 0.97652.
"""

from __future__ import annotations

import json
import math
import random
import subprocess
import sys

import pytest
from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "statistical-power" / "scripts" / "power_cluster_sim.py"


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)


def test_power_matches_noncentral_t_and_type1_error():
    p = run(
        "--effect",
        0.4,
        "--icc",
        0.05,
        "--cluster-size",
        20,
        "--clusters-per-arm",
        20,
        "--sims",
        1500,
        "--check-null",
        "--json",
    )
    assert p.returncode == 0, p.stderr
    r = json.loads(p.stdout)
    assert r["results"][0]["power"] == pytest.approx(0.9765, abs=0.02)
    assert 0.03 <= r["null_check"]["power"] <= 0.075
    assert r["design_effect"] == pytest.approx(1.95)


def test_design_effect_formula_by_simulation():
    # variance of the mean of one cluster of size n is (1 + (n-1)*icc)/n when total variance is 1
    rng = random.Random(3)
    icc, n, reps = 0.2, 10, 20000
    means = []
    for _ in range(reps):
        u = rng.gauss(0, math.sqrt(icc))
        means.append(u + sum(rng.gauss(0, math.sqrt(1 - icc)) for _ in range(n)) / n)
    var = sum(x * x for x in means) / reps
    assert var * n == pytest.approx(1 + (n - 1) * icc, rel=0.05)


def test_target_not_reached_exits_1():
    assert (
        run(
            "--effect", 0.1, "--icc", 0.1, "--cluster-size", 5, "--clusters-per-arm", 3, "--sims", 200, "--target", 0.8
        ).returncode
        == 1
    )


def test_usage_errors():
    assert run("--effect", 0.4, "--icc", 1.2, "--cluster-size", 5, "--clusters-per-arm", 10).returncode == 2
    assert run("--effect", 0.4, "--icc", 0.1, "--cluster-size", 5, "--clusters-per-arm", 1).returncode == 2


@pytest.mark.parametrize("alpha", ["0", "1", "-0.1", "1.5"])
def test_alpha_must_be_strictly_between_0_and_1(alpha):
    r = run("--effect", "0.3", "--icc", "0.05", "--cluster-size", "10", "--clusters-per-arm", "10", "--alpha", alpha)
    assert r.returncode == 2 and "alpha" in r.stderr
