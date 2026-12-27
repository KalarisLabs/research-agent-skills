"""Offline tests for skills/peer-review/scripts/lint_review.py."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from script_inventory import SKILLS

SCRIPT = SKILLS / "peer-review" / "scripts" / "lint_review.py"

VALID_REVIEW = """\
# Peer-review working draft — RV-1

# Comments to authors

## Evidence-bounded summary

This manuscript evaluates a synthetic cohort model for predicting hospital readmissions.

## Major comments

### Major comment M1

- Location: Section 3.1, Table 2
- Observation: Baseline calibration metrics are not reported for the validation split.
- Evidence or criterion: TRIPOD+AI reporting item on model calibration.
- Why it matters: Readers cannot assess whether predicted probabilities match observed risk.
- Requested action: Report calibration slope and intercept with confidence intervals for the validation split.

## Minor comments

### Minor comment m1

- Location: Figure 1 caption
- Observation: The axis unit abbreviation is undefined in the caption.
- Evidence or criterion: Clear figure labeling convention.
- Why it matters: Readers cannot interpret the plotted scale without checking the Methods section.
- Requested action: Define the abbreviation directly in the Figure 1 caption.

# Confidential comments to editor

## Reviewer disclosures

- Conflicts and editor clearance: None declared.
- Confidential to editor: I have no financial or collaborative conflict with the listed authors.
"""


def _run(tmp_path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        cwd=tmp_path,
        env=env,
    )


def _write_review(tmp_path: Path, text: str, name: str = "review.md") -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_complete_valid_review_passes(tmp_path: Path) -> None:
    review = _write_review(tmp_path, VALID_REVIEW)
    result = _run(tmp_path, str(review))
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    report = json.loads(result.stdout)
    assert report["schema_version"] == "2.0"
    assert report["valid"] is True
    assert report["status"] == "READY_FOR_HUMAN_REVIEW"
    assert report["errors"] == []
    assert report["warnings"] == []
    assert report["structured_comment_count"] == 2
    assert report["channel_separation"] == {
        "author_before_editor": True,
        "author_heading_count": 1,
        "editor_heading_count": 1,
    }
    assert [(c["comment_id"], c["kind"], c["missing_fields"], c["empty_fields"]) for c in report["comments"]] == [
        ("M1", "major", [], []),
        ("m1", "minor", [], []),
    ]


@pytest.mark.parametrize(
    "marker",
    [
        "Confidential to editor: private note leaked into author section.",
        "Editor-only: sensitive integrity note leaked into author section.",
    ],
)
def test_confidential_comment_in_author_channel_fails(tmp_path: Path, marker: str) -> None:
    text = VALID_REVIEW.replace(
        "## Evidence-bounded summary\n",
        f"## Evidence-bounded summary\n\n{marker}\n",
        1,
    )
    expected_line = next(i for i, line in enumerate(text.splitlines(), start=1) if marker in line)
    review = _write_review(tmp_path, text)
    result = _run(tmp_path, str(review))
    assert result.returncode == 1
    assert "leaked into author section" not in result.stdout
    report = json.loads(result.stdout)
    assert report["valid"] is False
    assert report["status"] == "REVISION_REQUIRED"
    assert {"code": "EDITOR_ONLY_CONTENT_IN_AUTHOR_CHANNEL", "field": f"line:{expected_line}"} in report["errors"]


def test_comment_missing_required_field_fails(tmp_path: Path) -> None:
    text = VALID_REVIEW.replace(
        "- Requested action: Report calibration slope and intercept with confidence intervals for the validation split.\n",
        "",
        1,
    )
    review = _write_review(tmp_path, text)
    result = _run(tmp_path, str(review))
    assert result.returncode == 1
    report = json.loads(result.stdout)
    assert report["valid"] is False
    assert report["status"] == "REVISION_REQUIRED"
    assert {"code": "ACTIONABILITY_FIELD_MISSING", "field": "M1:requested_action"} in report["errors"]
    m1 = next(c for c in report["comments"] if c["comment_id"] == "M1")
    assert m1["missing_fields"] == ["requested action"]
    assert m1["empty_fields"] == []


def test_empty_and_placeholder_fields_fail(tmp_path: Path) -> None:
    text = (
        VALID_REVIEW.replace("- Location: Section 3.1, Table 2", "- Location: TBD", 1)
        .replace(
            "- Observation: Baseline calibration metrics are not reported for the validation split.",
            "- Observation: [Write observation here]",
            1,
        )
        .replace("- Evidence or criterion: Clear figure labeling convention.", "- Evidence or criterion:   ", 1)
    )
    review = _write_review(tmp_path, text)
    result = _run(tmp_path, str(review))
    assert result.returncode == 1
    report = json.loads(result.stdout)
    errors = {(e["code"], e["field"]) for e in report["errors"]}
    assert ("ACTIONABILITY_FIELD_EMPTY", "M1:location") in errors
    assert ("ACTIONABILITY_FIELD_EMPTY", "M1:observation") in errors
    assert ("ACTIONABILITY_FIELD_EMPTY", "m1:evidence_or_criterion") in errors
    assert any(code == "UNRESOLVED_SCAFFOLD_PLACEHOLDER" for code, _ in errors)


def test_nonexistent_file_exits_two(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.md"
    result = _run(tmp_path, str(missing))
    assert result.returncode == 2
    assert result.stdout == ""
    assert "ERROR:" in result.stderr
    assert "does not exist" in result.stderr
    assert "Traceback" not in result.stderr


def test_non_markdown_input_exits_two(tmp_path: Path) -> None:
    txt = _write_review(tmp_path, VALID_REVIEW, name="review.txt")
    result = _run(tmp_path, str(txt))
    assert result.returncode == 2
    assert result.stdout == ""
    assert "ERROR:" in result.stderr
    assert ".md" in result.stderr
    assert "Traceback" not in result.stderr


def test_reversed_or_missing_channel_headings_fail(tmp_path: Path) -> None:
    reversed_text = """\
# Confidential comments to editor

## Disclosures

No conflicts.

# Comments to authors

### Major comment M1

- Location: Section 2
- Observation: Sample size rationale is absent.
- Evidence or criterion: Reproducibility standard.
- Why it matters: Power cannot be assessed.
- Requested action: Add the sample size justification.
"""
    rev = _write_review(tmp_path, reversed_text, name="reversed.md")
    result = _run(tmp_path, str(rev))
    assert result.returncode == 1
    codes = {e["code"] for e in json.loads(result.stdout)["errors"]}
    assert "CHANNEL_ORDER_INVALID" in codes

    missing_editor = VALID_REVIEW.split("# Confidential comments to editor", 1)[0]
    miss = _write_review(tmp_path, missing_editor, name="missing_editor.md")
    result = _run(tmp_path, str(miss))
    assert result.returncode == 1
    report = json.loads(result.stdout)
    codes = {e["code"] for e in report["errors"]}
    assert "EDITOR_CHANNEL_HEADING_REQUIRED_ONCE" in codes
    assert report["channel_separation"]["editor_heading_count"] == 0
    assert report["channel_separation"]["author_before_editor"] is False


def test_tone_decision_and_impersonation_rules_fail(tmp_path: Path) -> None:
    extra = "\n".join(
        [
            "This analysis is sloppy.",
            "The authors failed to understand the estimator.",
            "I recommend rejection based on these gaps.",
            "I am the editor handling this submission.",
        ]
    )
    text = VALID_REVIEW.replace(
        "## Evidence-bounded summary\n",
        f"## Evidence-bounded summary\n\n{extra}\n",
        1,
    )
    review = _write_review(tmp_path, text)
    result = _run(tmp_path, str(review))
    assert result.returncode == 1
    codes = {e["code"] for e in json.loads(result.stdout)["errors"]}
    assert {
        "ABUSIVE_OR_DISMISSIVE_LANGUAGE",
        "PERSONAL_ATTACK",
        "EDITORIAL_DECISION_LANGUAGE",
        "ROLE_IMPERSONATION_LANGUAGE",
    } <= codes


def test_warnings_keep_exit_code_zero(tmp_path: Path) -> None:
    text = (
        VALID_REVIEW.replace(
            "## Evidence-bounded summary\n",
            "## Evidence-bounded summary\n\nI replicated the analysis using the appendix table.\n",
            1,
        )
        + """
### Minor comment m2

- Location: Appendix A
- Observation: Table footnote omits the rounding rule.
- Evidence or criterion: Clear numerical reporting.
- Why it matters: Minor discrepancy may confuse readers.
- Requested action: State the decimal rounding rule.
"""
    )
    review = _write_review(tmp_path, text)
    result = _run(tmp_path, str(review))
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["valid"] is True
    assert report["status"] == "READY_FOR_HUMAN_REVIEW"
    warning_codes = {w["code"] for w in report["warnings"]}
    assert {
        "EXECUTION_CLAIM_REQUIRES_PROVENANCE",
        "AUTHOR_COMMENT_BLOCK_IN_EDITOR_CHANNEL",
    } <= warning_codes


def test_output_flag_and_force_overwrite(tmp_path: Path) -> None:
    review = _write_review(tmp_path, VALID_REVIEW)
    out = tmp_path / "report.json"

    first = _run(tmp_path, str(review), "-o", str(out))
    assert first.returncode == 0, first.stderr
    assert first.stdout == ""
    assert json.loads(out.read_text(encoding="utf-8"))["valid"] is True

    refused = _run(tmp_path, str(review), "-o", str(out))
    assert refused.returncode == 2
    assert "ERROR:" in refused.stderr
    assert "--force" in refused.stderr

    forced = _run(tmp_path, str(review), "-o", str(out), "--force")
    assert forced.returncode == 0, forced.stderr
    assert json.loads(out.read_text(encoding="utf-8"))["valid"] is True
