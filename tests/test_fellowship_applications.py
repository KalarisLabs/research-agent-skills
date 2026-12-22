"""Offline tests for eligibility_window.py."""

from __future__ import annotations

import json
import subprocess
import sys

from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "fellowship-applications" / "scripts" / "eligibility_window.py"
Q = [
    "--rule-quote",
    "must have a maximum of eight years experience in research",
    "--rule-source",
    "https://example.org/call",
]


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8", timeout=30
    )


def test_inside_window():
    r = run("--phd-date", "2020-06-20", "--deadline", "2027-03-01", "--max-years", "8", *Q, "--json")
    assert r.returncode == 0 and json.loads(r.stdout)["latest_eligible"] == "2028-06-20"


def test_outside_window():
    r = run("--phd-date", "2017-06-20", "--deadline", "2027-03-01", "--max-years", "8", *Q)
    assert r.returncode == 1 and "after the latest" in r.stdout


def test_break_months_extend_only_with_quote():
    base = ["--phd-date", "2017-06-20", "--deadline", "2027-03-01", "--max-years", "8", *Q]
    assert run(*base, "--break-months", "24").returncode == 2
    assert (
        run(*base, "--break-months", "24", "--break-quote", "career breaks are excluded from the count").returncode == 0
    )


def test_lower_bound_and_boundary_warning():
    r = run("--phd-date", "2022-06-20", "--deadline", "2027-03-01", "--min-years", "5", "--max-years", "15", *Q)
    assert r.returncode == 1 and "before the earliest" in r.stdout
    w = run("--phd-date", "2019-03-10", "--deadline", "2027-03-01", "--max-years", "8", *Q)
    assert w.returncode == 0 and "WARN" in w.stdout


def test_requires_quote_and_valid_dates():
    assert (
        run(
            "--phd-date",
            "2020-06-20",
            "--deadline",
            "2027-03-01",
            "--max-years",
            "8",
            "--rule-quote",
            "x",
            "--rule-source",
            "https://example.org",
        ).returncode
        == 2
    )
    assert run("--phd-date", "not-a-date", "--deadline", "2027-03-01", "--max-years", "8", *Q).returncode == 2
    assert run("--phd-date", "2028-01-01", "--deadline", "2027-03-01", "--max-years", "8", *Q).returncode == 2
