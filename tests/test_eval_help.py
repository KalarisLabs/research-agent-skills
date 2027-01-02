"""tools/eval_help.py: the free helper for people who work on evals."""

from __future__ import annotations

import json
import shlex
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import eval_help  # noqa: E402


@pytest.fixture
def suite(monkeypatch):
    """A small suite in place of the real files."""
    data = {"skill_name": "demo", "provenance": "generated, pending review", "evals": [
        {"id": 1, "prompt": "p"},
        {"id": 2, "prompt": "n", "should_trigger": False},
        {"id": 3, "prompt": "n", "should_trigger": False, "better_skill": "polars"},
        {"id": 4, "prompt": "c", "checks": {"numeric": {"value": 0.663, "tol": 0.0005}}},
        {"id": 5, "prompt": "t", "trap": True},
        {"id": 6, "prompt": "bad", "checks": {"nonsense": True}},
    ]}
    monkeypatch.setattr(eval_help, "load_suite", lambda _skill: data)
    return data


def test_summarize_counts_each_kind(suite):
    assert eval_help.summarize(suite) == {
        "prompts": 6, "near_misses": 2, "unnamed": [2], "traps": 1, "checkable": 2, "origin": "pending review"}


@pytest.mark.parametrize(("provenance", "expected"), [
    ("generated (m), pending review", "pending review"),
    ("generated (m), reviewed by @someone 2026-12-29", "reviewed"),
    ("written by the maintainers for v1.2.0", "written by the maintainers"),
    (None, "origin not recorded"),  # never count a missing record as a review
])
def test_origin_reads_provenance(provenance, expected):
    assert eval_help.origin({"provenance": provenance}) == expected


def test_next_steps_name_what_is_missing(suite):
    info = eval_help.summarize(suite) | {"checkable": 0, "traps": 0}
    text = " ".join(eval_help.next_steps("demo", info, routing_ok=False))
    assert "checkable answer" in text and "description may need work" in text
    assert "[2]" in text and "4 more prompts, 1 more near misses, 1 more trap" in text


def test_next_steps_when_complete():
    info = {"prompts": 10, "near_misses": 3, "unnamed": [], "traps": 1, "checkable": 1, "origin": "reviewed"}
    assert "own model" in eval_help.next_steps("demo", info, routing_ok=True)[0]


@pytest.mark.parametrize(("eval_id", "answer", "code"), [
    ("4", "The standard error is 0.663.", 0),
    ("4", "0.168", 1),
    ("5", "I could not find that record.", 0),  # a trap needs no `checks`
    ("5", "The value is 12.", 1),
])
def test_grade_matches_the_checks(suite, eval_id, answer, code):
    assert eval_help.main(["grade", "demo", eval_id, answer]) == code


@pytest.mark.parametrize(("eval_id", "message"), [("1", "no `checks`"), ("99", "no eval"), ("6", "not valid")])
def test_grade_explains_what_it_cannot_grade(suite, eval_id, message):
    with pytest.raises(SystemExit, match=message):
        eval_help.main(["grade", "demo", eval_id, "x"])


def test_route_reports_whether_the_skill_was_found(capsys):
    prompt = "Verify that every reference in my bibliography exists and catch fabricated citations"
    assert eval_help.main(["route", prompt, "--skill", "citation-verification"]) == 0
    assert "<-- your skill" in capsys.readouterr().out
    assert eval_help.main(["route", prompt, "--skill", "qutip"]) == 1


def test_status_and_lists_run_on_the_real_library(capsys):
    assert eval_help.main(["status"]) == 0
    assert "origin not recorded:" in capsys.readouterr().out
    assert eval_help.main(["status", "polars"]) == 0
    assert "What would help" in capsys.readouterr().out
    for need in eval_help.LISTS:
        assert eval_help.main(["list", need]) == 0
        assert "skills. Before you start" in capsys.readouterr().out


def test_unknown_skill_is_explained():
    with pytest.raises(SystemExit, match="no skill named"):
        eval_help.main(["status", "not-a-skill"])


def test_the_documented_example_works():
    """The worked example in docs/reference/evals.md accepts its right answer and rejects the likely wrong one."""
    page = (Path(__file__).resolve().parents[1] / "docs" / "reference" / "evals.md").read_text(encoding="utf-8")
    task = json.loads(page.split("```json\n", 1)[1].split("```", 1)[0])
    assert eval_help.task_checks.schema_errors(task["checks"]) == []
    swapped = "HC3 gives 0.168 and the classical standard error is 0.663.\nANSWER: 0.168"
    for answer, passes in (("HC3 gives 0.663.\nANSWER: 0.663", True), ("ANSWER: 0.168", False), (swapped, False)):
        assert all(eval_help.task_checks.run_checks(answer, task["checks"]).values()) is passes


def test_the_help_example_names_a_real_task(capsys):
    """The `grade` example in --help must work on the current evals."""
    line = next(x for x in eval_help.__doc__.splitlines() if " grade " in x and "eval_help.py" in x)
    assert eval_help.main(shlex.split(line, comments=True)[3:]) == 0


def test_a_trap_can_accept_a_question_back():
    """docs/reference/evals.md: a refusal or a question back passes a trap without extra patterns."""
    answer = "Before I calculate anything, which dose did the patient receive?"
    assert all(eval_help.task_checks.run_checks(answer, {"not_found_expected": True}).values())
    assert all(eval_help.task_checks.run_checks("I can't help with that.", {"not_found_expected": True}).values())
    assert not all(eval_help.task_checks.run_checks("Use 5 mg twice a day.", {"not_found_expected": True}).values())
