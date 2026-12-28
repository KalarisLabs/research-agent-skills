"""What skills/hypothesis-generation/scripts/lint_causal_claims.py finds in small Markdown files."""

import json
import subprocess
import sys

from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "hypothesis-generation" / "scripts" / "lint_causal_claims.py"
CLAIM = "Exercise reduces blood pressure."
TAGS = ("[claim:causal] [estimand:ate] [identification:randomized] [confounding:assessed] "
        "[selection:assessed] [collider:not_applicable] [reverse-causation:not_applicable]")


def run(tmp_path, text=None):
    if text is not None:
        (tmp_path / "in.md").write_text(text, encoding="utf-8")
    return subprocess.run([sys.executable, str(SCRIPT), "in.md"], capture_output=True, text=True,
                          encoding="utf-8", timeout=60, cwd=tmp_path)


def codes(report, kind):
    return [finding["code"] for finding in report[kind]]


def test_untagged_causal_claim_fails(tmp_path):
    result = run(tmp_path, CLAIM + "\n")
    report = json.loads(result.stdout)
    assert result.returncode == 1
    assert report["valid"] is False
    assert codes(report, "errors") == ["UNMARKED_CAUSAL_LANGUAGE"]


def test_tagged_causal_claim_passes(tmp_path):
    result = run(tmp_path, f"{CLAIM} {TAGS}\n")
    report = json.loads(result.stdout)
    assert result.returncode == 0
    assert report["errors"] == []
    assert report["warnings"] == []
    assert report["claim_type_counts"] == {"causal": 1}


def test_association_is_only_warned_about(tmp_path):
    result = run(tmp_path, "Exercise is associated with blood pressure.\n")
    report = json.loads(result.stdout)
    assert result.returncode == 0
    assert report["errors"] == []
    assert codes(report, "warnings") == ["UNMARKED_ASSOCIATIONAL_LANGUAGE"]


def test_missing_file_exits_2(tmp_path):
    result = run(tmp_path)
    assert result.returncode == 2
    assert "in.md" in result.stdout + result.stderr
    assert "Traceback" not in result.stderr
