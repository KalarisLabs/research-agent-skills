"""Tests for skills/meta-analysis scripts against published metafor/metadat documentation output.

Reference values (verified 2026-12-18):
- dat.bcg, measure="RR", rma(yi, vi) REML: https://wviechtb.github.io/metafor/reference/rma.uni.html
  and https://wviechtb.github.io/metadat/reference/dat.bcg.html
- dat.egger2001 (subset -16), measure="OR", regtest(): https://wviechtb.github.io/metafor/reference/regtest.html
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest
from common import SKILLS_DIR

SCRIPTS = SKILLS_DIR / "meta-analysis" / "scripts"

BCG = [  # trial, author, year, tpos, tneg, cpos, cneg, ablat
    (1, "Aronson", 1948, 4, 119, 11, 128, 44), (2, "Ferguson & Simes", 1949, 6, 300, 29, 274, 55),
    (3, "Rosenthal et al", 1960, 3, 228, 11, 209, 42), (4, "Hart & Sutherland", 1977, 62, 13536, 248, 12619, 52),
    (5, "Frimodt-Moller et al", 1973, 33, 5036, 47, 5761, 13), (6, "Stein & Aronson", 1953, 180, 1361, 372, 1079, 44),
    (7, "Vandiviere et al", 1973, 8, 2537, 10, 619, 19), (8, "TPT Madras", 1980, 505, 87886, 499, 87892, 13),
    (9, "Coetzee & Berjak", 1968, 29, 7470, 45, 7232, 27), (10, "Rosenthal et al", 1961, 17, 1699, 65, 1600, 42),
    (11, "Comstock et al", 1974, 186, 50448, 141, 27197, 18), (12, "Comstock & Webster", 1969, 5, 2493, 3, 2338, 33),
    (13, "Comstock et al", 1976, 27, 16886, 29, 17825, 33),
]
EGGER = [  # ai, n1i, ci, n2i (trials 1-15; ISIS-4 removed as in the metafor example)
    (1, 40, 2, 36), (9, 135, 23, 135), (2, 200, 7, 200), (1, 48, 1, 46), (10, 150, 8, 148), (1, 59, 9, 56),
    (1, 25, 3, 23), (0, 22, 1, 21), (6, 76, 11, 75), (1, 27, 7, 27), (2, 89, 12, 80), (5, 23, 13, 33),
    (4, 130, 8, 122), (90, 1159, 118, 1157), (4, 107, 17, 108),
]


def load(name: str):
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True,
                          encoding="utf-8", timeout=120)


@pytest.fixture
def bcg_es(tmp_path: Path) -> Path:
    raw = tmp_path / "bcg.csv"
    with raw.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["trial", "study", "year", "ai", "bi", "ci", "di", "ablat"])
        for t, a, yr, tp, tn, cp, cn, lat in BCG:
            w.writerow([t, a, yr, tp, tn, cp, cn, lat])
    out = tmp_path / "bcg_es.csv"
    r = run("effect_sizes.py", str(raw), "--measure", "RR", "--out", str(out), "--json")
    assert r.returncode == 0, r.stderr
    return out


@pytest.fixture
def egger_es(tmp_path: Path) -> Path:
    raw = tmp_path / "egger.csv"
    with raw.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["study", "ai", "n1i", "ci", "n2i"])
        for i, row in enumerate(EGGER, start=1):
            w.writerow([i, *row])
    out = tmp_path / "egger_es.csv"
    r = run("effect_sizes.py", str(raw), "--measure", "OR", "--out", str(out))
    assert r.returncode == 0, r.stderr
    return out


def test_bcg_effect_sizes_match_escalc(bcg_es: Path):
    rows = list(csv.DictReader(bcg_es.open(encoding="utf-8")))
    assert float(rows[0]["yi"]) == pytest.approx(-0.8893, abs=5e-5)
    assert float(rows[0]["vi"]) == pytest.approx(0.3256, abs=5e-5)
    assert float(rows[7]["yi"]) == pytest.approx(0.0120, abs=5e-5)
    assert float(rows[11]["vi"]) == pytest.approx(0.5325, abs=5e-5)


def test_bcg_reml_matches_metafor(bcg_es: Path):
    r = run("meta_pool.py", str(bcg_es), "--json", "--transf", "exp")
    assert r.returncode == 0, r.stderr
    res = json.loads(r.stdout)
    assert res["tau2"] == pytest.approx(0.3132, abs=5e-5)
    assert res["se_tau2"] == pytest.approx(0.1664, abs=5e-5)
    assert res["I2"] == pytest.approx(92.22, abs=5e-3)
    assert res["H2"] == pytest.approx(12.86, abs=5e-3)
    assert res["QE"] == pytest.approx(152.2330, abs=5e-4)
    c = res["coefficients"][0]
    assert (c["estimate"], c["se"], c["stat"]) == pytest.approx((-0.7145, 0.1798, -3.9744), abs=5e-5)
    assert (c["ci_lb"], c["ci_ub"]) == pytest.approx((-1.0669, -0.3622), abs=5e-5)
    pt = res["pred_transf"]
    assert (pt["pred"], pt["ci_lb"], pt["ci_ub"], pt["pi_lb"], pt["pi_ub"]) == pytest.approx(
        (0.4894, 0.3441, 0.6962, 0.1546, 1.5490), abs=5e-5)


def test_bcg_meta_regression_matches_metafor(bcg_es: Path):
    r = run("meta_pool.py", str(bcg_es), "--mods", "ablat,year", "--json")
    assert r.returncode == 0, r.stderr
    res = json.loads(r.stdout)
    assert res["tau2"] == pytest.approx(0.1108, abs=5e-5)
    assert res["se_tau2"] == pytest.approx(0.0845, abs=5e-5)
    assert res["I2"] == pytest.approx(71.98, abs=5e-3)
    assert res["R2"] == pytest.approx(64.63, abs=5e-3)
    assert res["QE"] == pytest.approx(28.3251, abs=5e-4)
    assert res["QM"] == pytest.approx(12.2043, abs=5e-4)
    assert res["QM_p"] == pytest.approx(0.0022, abs=5e-5)
    est = {c["name"]: c for c in res["coefficients"]}
    assert est["intrcpt"]["estimate"] == pytest.approx(-3.5455, abs=5e-4)
    assert est["intrcpt"]["se"] == pytest.approx(29.0959, abs=5e-4)
    assert est["ablat"]["estimate"] == pytest.approx(-0.0280, abs=5e-5)
    assert est["ablat"]["pval"] == pytest.approx(0.0062, abs=5e-5)
    assert est["year"]["stat"] == pytest.approx(0.1299, abs=5e-4)


def test_egger_tests_match_regtest(egger_es: Path):
    rows = list(csv.DictReader(egger_es.open(encoding="utf-8")))
    assert float(rows[0]["yi"]) == pytest.approx(-0.83034830, abs=1e-7)
    assert float(rows[7]["yi"]) == pytest.approx(-1.19170271, abs=1e-7)  # zero cell -> +0.5
    r = run("meta_pool.py", str(egger_es), "--bias", "--json")
    assert r.returncode == 0, r.stderr
    res = json.loads(r.stdout)
    assert res["tau2"] == pytest.approx(0.1911, abs=5e-5)
    assert res["coefficients"][0]["estimate"] == pytest.approx(-0.8745, abs=5e-5)
    lm = res["bias"]["egger_lm"]
    assert lm["stat"] == pytest.approx(-3.1783, abs=5e-4)
    assert lm["df"] == 13 and lm["pval"] == pytest.approx(0.0073, abs=5e-5)
    assert lm["limit_estimate"] == pytest.approx(-0.1512, abs=5e-5)
    assert lm["limit_ci"] == pytest.approx([-0.5130, 0.2106], abs=5e-5)
    rma = res["bias"]["egger_rma"]
    assert rma["stat"] == pytest.approx(-2.8062, abs=5e-4)
    assert rma["pval"] == pytest.approx(0.0050, abs=5e-5)
    assert rma["limit_estimate"] == pytest.approx(-0.1639, abs=5e-5)
    assert res["bias"]["pet_peese"]["selected"] == "PET"


def test_bias_not_assessed_below_k10(bcg_es: Path, tmp_path: Path):
    rows = list(csv.DictReader(bcg_es.open(encoding="utf-8")))[:6]
    small = tmp_path / "small.csv"
    with small.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    res = json.loads(run("meta_pool.py", str(small), "--bias", "--json").stdout)
    assert res["bias"]["status"] == "not-assessed"


def test_dl_requires_reason_and_runs(bcg_es: Path):
    assert run("meta_pool.py", str(bcg_es), "--method", "DL").returncode == 2
    r = run("meta_pool.py", str(bcg_es), "--method", "DL", "--dl-reason", "sensitivity", "--json")
    res = json.loads(r.stdout)
    assert 0 < res["tau2"] < 1 and res["dl_reason"] == "sensitivity"


def test_knha_uses_t(bcg_es: Path):
    res = json.loads(run("meta_pool.py", str(bcg_es), "--test", "knha", "--json").stdout)
    c = res["coefficients"][0]
    assert c["estimate"] == pytest.approx(-0.7145, abs=5e-5)
    assert c["ci_ub"] - c["ci_lb"] > 2 * 1.959 * 0.1798  # wider than the z interval here


def test_rejects_nonpositive_variance(tmp_path: Path):
    p = tmp_path / "bad.csv"
    p.write_text("yi,vi\n0.1,0.02\n0.3,0\n", encoding="utf-8")
    assert run("meta_pool.py", str(p)).returncode == 2


def test_smd_routes_agree():
    es = load("effect_sizes")
    g_means, v_means, _ = es.smd({"m1i": "10", "sd1i": "2", "n1i": "20", "m2i": "9", "sd2i": "2", "n2i": "20"})
    t = 0.5 / math.sqrt(1 / 20 + 1 / 20)  # d = 0.5 with pooled SD 2
    g_t, _, route = es.smd({"ti": str(t), "n1i": "20", "n2i": "20"})
    g_f, _, _ = es.smd({"fi": str(t * t), "n1i": "20", "n2i": "20", "sign": "1"})
    assert route == "t" and g_t == pytest.approx(g_means) and g_f == pytest.approx(g_means)
    # Hedges' J(38) ~ 1 - 3/(4*38 - 1) to 1e-4
    assert g_means / 0.5 == pytest.approx(1 - 3 / (4 * 38 - 1), abs=1e-4)
    assert v_means == pytest.approx(0.1 + g_means ** 2 / 80)
    with pytest.raises(es.RowError):
        es.smd({"fi": "4", "n1i": "20", "n2i": "20"})  # F without sign


def test_conversions_round_trip():
    es = load("effect_sizes")
    y, v, _ = es.convert({"yi": "0.5", "vi": "0.04"}, "d2logor")
    back, vback, _ = es.convert({"yi": str(y), "vi": str(v)}, "logor2d")
    assert (back, vback) == pytest.approx((0.5, 0.04))
    d, _, _ = es.convert({"yi": "0.3", "vi": "0.01"}, "r2d")
    r, _, _ = es.convert({"yi": str(d), "vi": "0.1", "n1i": "1e9", "n2i": "1e9"}, "d2r")
    assert r == pytest.approx(0.3, abs=1e-6)


def test_dist_helpers():
    d = load("_dist")
    assert d.chi2_sf(3.841458820694124, 1) == pytest.approx(0.05, abs=1e-9)
    assert d.t_sf(2.0, 10) * 2 == pytest.approx(0.07338803, abs=1e-7)
    assert d.f_sf(4.0, 1, 10) == pytest.approx(d.t_sf(2.0, 10) * 2, abs=1e-10)
    assert d.t_ppf(0.975, 13) == pytest.approx(2.160369, abs=1e-5)


def test_forest_and_funnel_plots(bcg_es: Path, tmp_path: Path):
    pytest.importorskip("matplotlib")
    f1, f2 = tmp_path / "forest.png", tmp_path / "funnel.png"
    r = run("meta_pool.py", str(bcg_es), "--forest", str(f1), "--funnel", str(f2), "--transf", "exp")
    assert r.returncode == 0, r.stderr
    assert f1.stat().st_size > 1000 and f2.stat().st_size > 1000
