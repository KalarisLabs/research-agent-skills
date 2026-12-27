"""Tests for actions/check-references (offline: the lookup is replaced)."""

from __future__ import annotations

import importlib.util
import json
import urllib.error
from pathlib import Path

import pytest
import yaml

ACTION = Path(__file__).resolve().parents[1] / "actions" / "check-references"
spec = importlib.util.spec_from_file_location("check_references_action", ACTION / "check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

BIB = """@article{good1, title={A}, doi={10.1/a}}

@article{bad1,
  title={B}, doi={10.1/b}}
"""


@pytest.fixture
def repo(tmp_path, monkeypatch):
    (tmp_path / "refs.bib").write_text(BIB, encoding="utf-8")
    monkeypatch.setenv("GITHUB_WORKSPACE", str(tmp_path))
    monkeypatch.setenv("GITHUB_OUTPUT", str(tmp_path / "out"))
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(tmp_path / "summary.md"))
    for name in ("INPUT_FILES", "INPUT_FAIL_ON", "INPUT_BADGE_FILE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(check, "DELAY", 0)
    return tmp_path


def fake(status, problem="wrong"):
    return lambda e: {"key": e["_key"], "status": "verified" if e["_key"] == "good1" else status,
                      "problems": [] if e["_key"] == "good1" else [problem]}


def test_problem_fails_and_is_reported_on_its_line(repo, monkeypatch, capsys):
    monkeypatch.setattr(check, "check_entry", fake("mismatch"))
    monkeypatch.setenv("INPUT_BADGE_FILE", ".github/references.json")
    assert check.main() == 1
    assert "::error file=refs.bib,line=3::bad1: mismatch. wrong" in capsys.readouterr().out
    assert (repo / "out").read_text() == "checked=2\nverified=1\nproblems=1\n"
    badge = json.loads((repo / ".github" / "references.json").read_text())
    assert badge["message"].startswith("1/2 on 20") and badge["color"] == "red"


@pytest.mark.parametrize(("status", "fail_on", "code"), [
    ("mismatch", "never", 0), ("mismatch", "retracted", 0), ("retracted", "retracted", 1), ("retracted", "problems", 1),
    ("uncertain", "problems", 0), ("verified", "problems", 0)])
def test_fail_on(repo, monkeypatch, status, fail_on, code):
    monkeypatch.setattr(check, "check_entry", fake(status))
    monkeypatch.setenv("INPUT_FAIL_ON", fail_on)
    assert check.main() == code


def test_failed_lookup_is_a_warning_and_never_counts_as_verified(repo, monkeypatch, capsys):
    def down(_):
        raise urllib.error.URLError("down")
    monkeypatch.setattr(check, "check_entry", down)
    assert check.main() == 0
    out = capsys.readouterr().out
    assert "::warning" in out and "0 verified" in out and "2 undecided" in out


def test_a_skipped_retraction_check_is_not_verified(repo, monkeypatch, capsys):
    """Uses the skill's real wording, so a change there breaks this test instead of hiding the warning."""
    verify = check.sys.modules["verify_citations"]

    def down(_):
        raise urllib.error.URLError("down")
    monkeypatch.setattr(verify, "_lookup_doi", down)
    best = {"doi": "10.1/x", "title": "A", "year": None, "first_author": "", "notices": []}
    monkeypatch.setattr(check, "check_entry", lambda e: verify._classify_title_match(
        {"key": e["_key"], "status": "", "problems": []}, dict(best), "A", "", ""))
    assert check.main() == 0
    out = capsys.readouterr().out
    assert "0 verified" in out and "::warning" in out and "retraction check skipped" in out


@pytest.mark.parametrize(("name", "value"), [
    ("INPUT_FILES", "../*.bib"), ("INPUT_FILES", "/etc/*.bib"), ("INPUT_FILES", "none/*.bib"),
    ("INPUT_FAIL_ON", "sometimes"), ("INPUT_BADGE_FILE", "../badge.json")])
def test_bad_settings_stop_the_job(repo, monkeypatch, name, value):
    monkeypatch.setattr(check, "check_entry", fake("verified"))
    monkeypatch.setenv(name, value)
    assert check.main() == 2


def test_bib_content_cannot_start_a_workflow_command_or_break_the_table(repo, monkeypatch, capsys):
    monkeypatch.setattr(check, "check_entry", fake("mismatch", "x\n::set-output name=a::b | <img> %"))
    check.main()
    lines = capsys.readouterr().out.splitlines()
    assert not any(line.startswith("::set-output") for line in lines)
    assert "\\| &lt;img>" in (repo / "summary.md").read_text()


def test_metadata_passes_inputs_through_the_environment():
    """Inputs placed directly in `run` would let a workflow input inject shell code."""
    meta = yaml.safe_load((ACTION / "action.yml").read_text(encoding="utf-8"))
    step = meta["runs"]["steps"][0]
    assert "${{" not in step["run"]
    readme = (ACTION / "README.md").read_text(encoding="utf-8")
    assert all(f"`{name}`" in readme for name in [*meta["inputs"], *meta["outputs"]])


def test_a_repeated_key_and_a_split_header_get_their_own_lines(tmp_path, monkeypatch):
    bib = tmp_path / "refs.bib"
    bib.write_text("@article{a, title={A}}\n@article{\n  b, title={B}}\n@article{a, title={C}}\n", encoding="utf-8")
    monkeypatch.setattr(check, "check_entry", lambda e: {"key": e["_key"], "status": "not-found", "problems": []})
    monkeypatch.setattr(check, "DELAY", 0)
    assert [r["line"] for r in check.check_file(bib)] == [1, 2, 4]
