"""Tests for skills/statistical-consistency-check.

References:
- scrutiny GRIM vignette (https://cran.r-project.org/web/packages/scrutiny/vignettes/grim.html, read 2026-12-22):
  grim(x = 5.27, n = 43, digits_x = 2) is FALSE.
- scrutiny GRIMMER vignette (.../grimmer.html): grimmer(x = 7.3, sd = 2.51, n = 12, digits_x = 1, digits_sd = 2) is FALSE.
- Tail probabilities were cross-checked against scipy.stats on 2026-12-22 (t(28)=2.20 -> 0.036225; F(2,45)=3.10 -> 0.054791;
  chi2(3)=5.00 -> 0.171797; r(48)=.35 -> 0.012715).
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys

import pytest
from common import SKILLS_DIR

SCRIPTS = SKILLS_DIR / "statistical-consistency-check" / "scripts"
spec = importlib.util.spec_from_file_location("sc_dist", SCRIPTS / "_dist.py")
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)


def run(script, *args, stdin=None):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *map(str, args)], capture_output=True, text=True, input=stdin
    )


@pytest.mark.parametrize(
    "fn,args,expected",
    [
        (D.t_sf2, (2.20, 28), 0.0362254848),
        (D.f_sf, (3.10, 2, 45), 0.0547907743),
        (D.chi2_sf, (5.0, 3), 0.1717971443),
        (D.r_sf2, (0.35, 48), 0.0127154451),
        (D.norm_sf2, (1.96,), 0.0499957903),
    ],
)
def test_distributions_match_scipy(fn, args, expected):
    assert fn(*args) == pytest.approx(expected, rel=1e-7)


def test_grim_published_cases():
    assert run("grim_check.py", "--mean", "5.27", "--n", "43").returncode == 1
    assert run("grim_check.py", "--mean", "5.26", "--n", "43").returncode == 0
    assert run("grim_check.py", "--mean", "5.30", "--n", "20").returncode == 0  # 106/20 = 5.30


def test_grim_items_and_decimals_matter():
    # 3 items averaged, n=10: granularity 1/30, so 5.27 (158/30 = 5.2667) is possible
    assert run("grim_check.py", "--mean", "5.27", "--n", "10", "--items", "3").returncode == 0


def test_grimmer_published_case():
    p = run("grim_check.py", "--mean", "7.3", "--sd", "2.51", "--n", "12", "--json")
    r = json.loads(p.stdout)
    assert p.returncode == 1
    assert r["results"][0]["consistent"] is True and r["results"][1]["consistent"] is False
    assert "necessary" in r["results"][1]["caveat"]


def test_grimmer_accepts_a_real_sample(tmp_path):
    xs = [1, 2, 2, 3, 3, 3, 4, 5, 5, 6]
    n, m = len(xs), sum(xs) / len(xs)
    sd = (sum((x - m) ** 2 for x in xs) / (n - 1)) ** 0.5
    p = run("grim_check.py", "--mean", f"{m:.2f}", "--sd", f"{sd:.2f}", "--n", n, "--min", 1, "--max", 6)
    assert p.returncode == 0, p.stdout


def test_grimmer_respects_scale_bounds():
    # mean 2.0 on a 1-3 scale with n=10 cannot have SD 5
    assert (
        run("grim_check.py", "--mean", "2.0", "--sd", "5.00", "--n", "10", "--min", "1", "--max", "3").returncode == 1
    )


def test_stats_check_flags_and_decision_error(tmp_path):
    f = tmp_path / "m.txt"
    f.write_text(
        "t(28) = 2.20, p = .04. t(28) = 2.20, p = .01. F(2, 45) = 3.10, p < .05. chi2(3) = 5.00, p = .17. r(48) = .35, p = .01.\n"
    )
    p = run("stats_check.py", f, "--json")
    r = json.loads(p.stdout)
    assert p.returncode == 1 and r["n_checked"] == 5 and r["n_inconsistent"] == 2 and r["n_decision_errors"] == 1
    by = {x["text"]: x for x in r["results"]}
    assert by["t(28) = 2.20, p = .04"]["consistent"] is True
    assert by["t(28) = 2.20, p = .01"]["consistent"] is False
    assert by["F(2, 45) = 3.10, p < .05"]["decision_error"] is True


def test_stats_check_rounding_boundary(tmp_path):
    # t(28)=2.05 gives p=.0500 on rounding of the statistic, so "p < .05" is consistent only via the rounding range
    f = tmp_path / "m.txt"
    f.write_text("t(28) = 2.05, p = .05.\n")
    assert run("stats_check.py", f).returncode == 0


def test_stats_check_nothing_found(tmp_path):
    f = tmp_path / "m.txt"
    f.write_text("No statistics here.\n")
    assert run("stats_check.py", f).returncode == 3
    assert run("stats_check.py", tmp_path / "missing.txt").returncode == 2


def test_stats_check_non_utf8_input(tmp_path):
    f = tmp_path / "latin.txt"
    f.write_bytes(b"Le r\xe9sum\xe9, t(28) = 2.10, p = .045.\n")
    p = run("stats_check.py", f)
    assert p.returncode == 2
    assert "latin.txt" in p.stderr and "not UTF-8" in p.stderr
    assert "Traceback" not in p.stderr


def test_stats_check_stdin_non_utf8_under_surrogateescape():
    p = subprocess.run(
        [sys.executable, str(SCRIPTS / "stats_check.py"), "-"],
        input=b"Le r\xe9sum\xe9, t(28) = 2.10, p = .045.\n",
        capture_output=True,
        env={**os.environ, "PYTHONIOENCODING": "utf-8:surrogateescape"},
    )
    assert p.returncode == 2
    assert "stdin is not UTF-8" in p.stderr.decode()
    assert "Traceback" not in p.stderr.decode()


def test_stats_check_stdin_valid_utf8_under_ascii():
    p = subprocess.run(
        [sys.executable, str(SCRIPTS / "stats_check.py"), "-"],
        input="Le r\u00e9sum\u00e9, t(28) = 2.10, p = .045.\n".encode(),
        capture_output=True,
        env={**os.environ, "PYTHONIOENCODING": "ascii"},
    )
    assert p.returncode == 0
    assert p.stderr == b""


def test_trace_numbers(tmp_path):
    m = tmp_path / "m.md"
    m.write_text(
        "We found a mean of 4.52 (SD = 1.20; see Smith, 2019 [12]). The effect was 12.5% larger, p = .031. Cohen's d was 0.80.\n"
    )
    o = tmp_path / "o.json"
    o.write_text('{"mean": 4.5213, "sd": 1.2, "ratio": 0.125, "p": 0.0312}')
    p = run("trace_numbers.py", m, "--outputs", o, "--json")
    r = json.loads(p.stdout)
    assert p.returncode == 1 and r["n_traced"] == 4 and [u["text"] for u in r["untraced"]] == ["0.80"]
    assert any(t["how"].startswith("fraction") for t in r["traced"] if t["text"] == "12.5%")


def test_trace_numbers_all_traced_and_sign(tmp_path):
    m = tmp_path / "m.md"
    m.write_text("The coefficient was \u22120.42.\n", encoding="utf-8")
    o = tmp_path / "o.txt"
    o.write_text("beta = 0.42\n")
    r = json.loads(run("trace_numbers.py", m, "--outputs", o, "--json").stdout)
    assert r["n_untraced"] == 0 and "sign differs" in r["traced"][0]["how"]


def test_negative_f_and_chi_square_are_invalid_not_absolute_valued():
    r = run("stats_check.py", "-", "--json", stdin="F(1, 20) = -4.35, p = .05. chi2(2) = -5.99, p = .05.")
    rep = json.loads(r.stdout)
    assert r.returncode == 1 and rep["n_inconsistent"] == 2
    assert all(x["invalid"].endswith("cannot be negative") for x in rep["results"])
