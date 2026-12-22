"""Offline tests for irb-ethics-application scripts."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

S = SKILLS_DIR / "irb-ethics-application" / "scripts"


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(S / script), *args], capture_output=True, text=True,
                          encoding="utf-8", timeout=60)


GOOD = """# Key information
This is a research study. It asks why students sleep as they do. The purpose is to learn habits.
You will answer a survey. It takes 15 minutes. These are the procedures.
Risks: you may feel some discomfort. Benefits: there is no direct benefit to you.
Alternatives: you can choose not to participate. Your answers are kept confidential.
Payment: you get a gift card. Contact us by email or phone with questions.
Taking part is voluntary. You may stop at any time. This information may be used for future research.
"""


def test_consent_pass_and_fail(tmp_path: Path):
    f = tmp_path / "c.md"
    f.write_text(GOOD, encoding="utf-8")
    r = run("consent_check.py", str(f), "--json", "--target-grade", "12")
    assert r.returncode == 0, r.stdout
    assert json.loads(r.stdout)["missing_elements"] == []
    bad = tmp_path / "b.md"
    bad.write_text("We study things. Please sign here.", encoding="utf-8")
    r = run("consent_check.py", str(bad), "--json")
    assert r.returncode == 1 and json.loads(r.stdout)["missing_elements"]
    assert run("consent_check.py", str(tmp_path / "none.md")).returncode == 2


def answers(tmp_path: Path, **over: str) -> Path:
    base = dict(adults_only="yes", interviews_surveys_or_tests="yes", identifiable="no", sensitive_disclosure_risk="no",
                deception="no", benign_intervention="no", secondary_existing_data="no", publicly_available="no",
                prisoners="no", minors="no", fda_regulated="no", physical_procedure="no",
                collects_biospecimens="no", broad_consent_used="no")
    base.update(over)
    p = tmp_path / "a.txt"
    p.write_text("\n".join(f"{k}={v}" for k, v in base.items()), encoding="utf-8")
    return p


def test_screen_path(tmp_path: Path):
    r = run("screen_path.py", str(answers(tmp_path)), "--json")
    assert r.returncode == 0 and "46.104(d)(2)(i)" in r.stdout
    r = run("screen_path.py", str(answers(tmp_path, minors="yes", adults_only="no")), "--json")
    assert json.loads(r.stdout)["candidate_exempt_categories"] == [] and json.loads(r.stdout)["blockers"]
    r = run("screen_path.py", str(answers(tmp_path, fda_regulated="yes")), "--json")
    assert json.loads(r.stdout)["blockers"]
    bad = tmp_path / "x.txt"
    bad.write_text("foo=maybe", encoding="utf-8")
    assert run("screen_path.py", str(bad)).returncode == 2
