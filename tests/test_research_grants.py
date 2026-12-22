"""Offline tests for the research-grants gate scripts."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
from common import SKILLS_DIR

SK = SKILLS_DIR / "research-grants"
ASSETS = SK / "assets"


def run(script: str, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SK / "scripts" / script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=cwd,
        timeout=60,
    )


@pytest.fixture
def work(tmp_path: Path) -> Path:
    for f in ASSETS.glob("*.yaml"):
        (tmp_path / f.name).write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
    return tmp_path


GOOD = (
    "# Project Summary\nWe study x.\n# Project Narrative\nOne. Two. Three.\n# Specific Aims\n"
    + "word " * 300
    + "\n# Research Strategy\n## Significance\nsignificance and innovation here\n## Innovation\nb\n"
    "## Approach\nrigor, power and alternative plans\n# Data Management and Sharing Plan\nplan\n"
)


def test_validate_flags_missing_saved_source(work: Path):
    r = run("validate_requirements.py", str(work / "requirements.template.yaml"), "--today", "2026-12-22", "--json")
    assert r.returncode == 1
    assert "saved copy not found" in r.stdout + r.stderr


def test_validate_rejects_number_without_quote(work: Path):
    req = work / "bad.yaml"
    req.write_text(
        "target: {funder: X, programme: P, call_id: C, stage: full, deadline: '2099-01-01'}\n"
        "sources:\n  - {id: S1, title: t, url: 'https://example.org', retrieved: '2026-12-20'}\n"
        "sections:\n  - id: a\n    title: A\n    required: true\n    limit: {value: 5, unit: pages}\n    source: S1\n",
        encoding="utf-8",
    )
    r = run("validate_requirements.py", str(req), "--today", "2026-12-22")
    assert r.returncode == 1


def test_validate_bad_path_is_usage_error(tmp_path: Path):
    assert run("validate_requirements.py", str(tmp_path / "nope.yaml")).returncode == 2


def test_check_limits_pass_and_fail(work: Path):
    (work / "d.md").write_text(GOOD, encoding="utf-8")
    ok = run(
        "check_limits.py",
        str(work / "d.md"),
        "--req",
        str(work / "requirements.template.yaml"),
        "--only",
        "specific_aims",
        "--words-per-page",
        "500",
        "--json",
    )
    assert ok.returncode == 0, ok.stdout + ok.stderr
    (work / "d.md").write_text(GOOD.replace("word " * 300, "word " * 900), encoding="utf-8")
    bad = run(
        "check_limits.py",
        str(work / "d.md"),
        "--req",
        str(work / "requirements.template.yaml"),
        "--only",
        "specific_aims",
        "--words-per-page",
        "500",
    )
    assert bad.returncode == 1


def test_check_limits_does_not_guess_pages(work: Path):
    (work / "d.md").write_text(GOOD, encoding="utf-8")
    r = run(
        "check_limits.py",
        str(work / "d.md"),
        "--req",
        str(work / "requirements.template.yaml"),
        "--only",
        "specific_aims",
        "--json",
    )
    assert "not-checked" in r.stdout or r.returncode != 0


def test_check_sections(work: Path):
    (work / "d.md").write_text(GOOD, encoding="utf-8")
    assert (
        run("check_sections.py", str(work / "d.md"), "--req", str(work / "requirements.template.yaml")).returncode == 0
    )
    (work / "d.md").write_text(GOOD + "[INPUT NEEDED: aim 2]\n", encoding="utf-8")
    final = run("check_sections.py", str(work / "d.md"), "--req", str(work / "requirements.template.yaml"), "--final")
    assert final.returncode == 1


def test_criteria_matrix(work: Path):
    (work / "d.md").write_text(GOOD, encoding="utf-8")
    r = run(
        "criteria_matrix.py",
        "--req",
        str(work / "requirements.template.yaml"),
        "--outline",
        str(work / "outline.template.yaml"),
        "--draft",
        str(work / "d.md"),
    )
    assert r.returncode == 0, r.stdout


def test_criteria_matrix_orphan(work: Path):
    (work / "o.yaml").write_text(
        "sections:\n  - section: x\n    title: Specific Aims\n    maps_to_criteria: [NIH.F1]\n", encoding="utf-8"
    )
    r = run("criteria_matrix.py", "--req", str(work / "requirements.template.yaml"), "--outline", str(work / "o.yaml"))
    assert r.returncode == 1


def test_budget_recompute_and_mismatch(work: Path):
    r = run("budget_check.py", str(work / "budget.example.yaml"), "--json")
    assert r.returncode == 1  # stated total 0 differs from the recomputed total
    assert "194585" in r.stdout.replace(",", "").replace(".0", "")


def test_budget_rate_without_source_fails(work: Path):
    (work / "b.yaml").write_text(
        "currency: USD\nyears: 1\nindirect: {rate: 0.5, base: TDC}\n"
        "items:\n  - {category: supplies, name: s, amount: 100}\n",
        encoding="utf-8",
    )
    assert run("budget_check.py", str(work / "b.yaml")).returncode in (1, 2)


def test_coverage_check(work: Path):
    (work / "c.yaml").write_text(
        "critiques:\n  - {id: R1.1, text: no power analysis, severity: major}\n"
        "  - {id: R1.2, text: unclear aim, severity: minor}\n",
        encoding="utf-8",
    )
    (work / "resp.md").write_text("R1.1: we added a power analysis (see: Approach).\n", encoding="utf-8")
    (work / "rev.md").write_text("# Approach\ntext\n", encoding="utf-8")
    r = run(
        "coverage_check.py",
        "--critiques",
        str(work / "c.yaml"),
        "--response",
        str(work / "resp.md"),
        "--draft",
        str(work / "rev.md"),
        "--json",
    )
    assert r.returncode == 1  # R1.2 unanswered
    (work / "resp.md").write_text(
        "R1.1: added (see: Approach).\nR1.2: we decline this change because the aim is already defined in the Specific Aims page.\n",
        encoding="utf-8",
    )
    ok = run(
        "coverage_check.py",
        "--critiques",
        str(work / "c.yaml"),
        "--response",
        str(work / "resp.md"),
        "--draft",
        str(work / "rev.md"),
    )
    assert ok.returncode == 0, ok.stdout


def test_facts_yaml_has_quotes():
    text = (SK / "references" / "facts.yaml").read_text(encoding="utf-8")
    assert text.count("quote:") == text.count("key:") > 20
    json.dumps(text)
