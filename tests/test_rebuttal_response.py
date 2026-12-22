"""Offline tests for skills/rebuttal-and-response-to-reviewers/scripts/check_response.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "rebuttal-and-response-to-reviewers" / "scripts" / "check_response.py"
REVIEWS = """Reviewer 1
1. The sample size of 46 is small; please justify.
2. Figure 2 axis labels are unreadable.

Reviewer 2
The authors should address missing baseline HbA1c data.

Please also cite Smith 2020.
"""
FACTS = "Excluded 14 patients: HR 0.72 (95% CI 0.58-0.89) became 0.74 (0.59-0.93)."
GOOD = """### R1.1
**Response:** We agree and have added this as a limitation.
**Change:** Limitations paragraph (Section 4.3, p. 12, lines 301-309).
### R1.2
**Response:** We have enlarged the axis labels.
**Change:** Figure 2 redrawn.
### R2.1
**Response:** We excluded the 14 patients; the HR changed from 0.72 (95% CI 0.58-0.89) to 0.74 (0.59-0.93).
**Change:** Section 3.2, [to fill: line numbers].
### R2.2
**Response:** We did not add this citation.
**Change:** No change: the cited work studies a different population and outcome.
"""


def run(tmp_path: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8", timeout=60
    )


def files(tmp_path: Path, response: str) -> tuple[Path, Path, Path]:
    rv, rs, fc = tmp_path / "reviews.txt", tmp_path / "response.md", tmp_path / "facts.txt"
    rv.write_text(REVIEWS, encoding="utf-8")
    rs.write_text(response, encoding="utf-8")
    fc.write_text(FACTS, encoding="utf-8")
    return rv, rs, fc


def test_skeleton_splits_numbered_and_paragraph_comments(tmp_path):
    rv, _, _ = files(tmp_path, "")
    r = run(tmp_path, "skeleton", str(rv), "--json")
    assert r.returncode == 0, r.stderr
    ids = [c["id"] for c in json.loads(r.stdout)]
    assert ids == ["R1.1", "R1.2", "R2.1", "R2.2"]


def test_good_response_passes(tmp_path):
    rv, rs, fc = files(tmp_path, GOOD)
    r = run(tmp_path, "check", str(rs), "--reviews", str(rv), "--facts", str(fc), "--json")
    rep = json.loads(r.stdout)
    assert r.returncode == 0, rep["findings"]
    assert rep["answered"] == 4 and any(f["code"] == "placeholder" for f in rep["findings"])


def test_missing_comment_invented_number_and_bare_no_change_fail(tmp_path):
    bad = GOOD.replace("### R2.2", "### R9.9").replace(
        "added this as a limitation", "added a power analysis (power 0.81)"
    )
    bad = bad.replace("No change: the cited work studies a different population and outcome.", "No change: fine.")
    rv, rs, fc = files(tmp_path, bad)
    r = run(tmp_path, "check", str(rs), "--reviews", str(rv), "--facts", str(fc), "--json")
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert r.returncode == 1
    assert {"unanswered", "untraceable-number", "no-change-unjustified", "unknown-id"} <= codes


def test_skeleton_todos_and_length_limit_fail(tmp_path):
    rv, _, _ = files(tmp_path, "")
    skel = run(tmp_path, "skeleton", str(rv)).stdout
    _, rs, _ = files(tmp_path, skel)
    r = run(tmp_path, "check", str(rs), "--reviews", str(rv), "--max-chars", "100", "--json")
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert r.returncode == 1 and {"empty-response", "todo-left", "over-char-limit"} <= codes


def test_reviewer_comment_style_ids(tmp_path):
    rv = tmp_path / "r.txt"
    rv.write_text("Reviewer 2, Comment 3: 'Address the missing data.'\n", encoding="utf-8")
    rs = tmp_path / "s.md"
    rs.write_text(
        "Reviewer 2, Comment 3\nResponse: We have added an analysis.\nChange: Section 2.1.\n", encoding="utf-8"
    )
    r = run(tmp_path, "check", str(rs), "--reviews", str(rv), "--json")
    assert r.returncode == 0, r.stdout


def test_no_reviewer_headings_is_input_error(tmp_path):
    rv = tmp_path / "r.txt"
    rv.write_text("just some text\n", encoding="utf-8")
    assert run(tmp_path, "skeleton", str(rv)).returncode == 2
