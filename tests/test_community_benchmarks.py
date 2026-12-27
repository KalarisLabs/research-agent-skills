"""Result files in benchmarks/community must be complete, valid runs with nothing private in them."""

import copy
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "benchmarks" / "community"
FILES = sorted(FOLDER.glob("*.json"))
CONDITIONS = {"no-skill", "skill-direct"}
PRIVATE = re.compile(r"https?://|/Users/|/home/|[A-Z]:\\\\|\bsk-[\w-]{8,}|[\w.+-]+@[\w-]+\.\w+")


def problems(name: str, report: dict) -> list[str]:
    """Everything that stops a result file from being accepted."""
    out = []
    match = re.fullmatch(r"([a-z0-9-]+?)--[a-z0-9._-]+\.json", name)
    if not match:
        out.append("name the file <skill>--<model>.json, in lower case")
    for key in ("date", "commit", "weak", "trials", "validity", "results"):
        if not report.get(key):
            out.append(f"'{key}' is missing; send the file matrix.py wrote")
    if out:
        return out
    if str(report["commit"]).endswith("-dirty"):
        out.append("the run used changed skills or evals; run it on an unchanged copy of main")
    if not report["validity"].get("valid"):
        out.append("the run is not valid (too many failed calls); run it again")
    rows = report["results"]
    skills = {r["skill"] for r in rows}
    if skills != {match[1]}:
        out.append(f"the file name says {match[1]} but the run covers {', '.join(sorted(skills))}")
    if not (ROOT / "skills" / match[1] / "SKILL.md").exists():
        out.append(f"there is no skill called {match[1]}")
    for model in report["weak"]:
        seen = {(r["condition"], r["id"], r["trial"]) for r in rows if r["model"] == model}
        tasks = {(i, t) for _, i, t in seen}
        if any((c, i, t) not in seen for c in CONDITIONS for i, t in tasks) or not tasks:
            out.append(f"{model}: every task needs a run with the skill and a run without it")
    # skipped_checks may name public pages that a check could not reach, so it is left out here.
    visible = {**report, "results": [{k: v for k, v in r.items() if k != "skipped_checks"} for r in rows]}
    if PRIVATE.search(json.dumps(visible)):
        out.append("the file contains a web address, a path, an email address or a key; use --base-url, not MODEL@URL")
    return out


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_community_result_is_acceptable(path):
    assert problems(path.name, json.loads(path.read_text(encoding="utf-8"))) == []


def _report() -> dict:
    rows = [{"model": "openai-compat:m", "condition": c, "id": "cv-1", "skill": "citation-verification", "trial": 0,
             "error": False, "passed": True} for c in sorted(CONDITIONS)]
    return {"date": "2027-01-02", "commit": "a" * 40, "weak": ["openai-compat:m"], "trials": 1,
            "validity": {"valid": True}, "results": rows}


def test_a_good_report_passes():
    assert problems("citation-verification--m.json", _report()) == []


@pytest.mark.parametrize(("change", "message"), [
    (lambda r: r.pop("commit"), "'commit' is missing"),
    (lambda r: r.update(commit="abc-dirty"), "unchanged copy"),
    (lambda r: r.update(validity={"valid": False}), "not valid"),
    (lambda r: r["results"].pop(), "with the skill and a run without it"),
    (lambda r: r["results"][0].update(detail="see http://10.0.0.5/v1"), "web address"),
    (lambda r: r["results"][0].update(detail="/Users/someone/x"), "web address"),
    (lambda r: [x.update(skill="apa7") for x in r["results"]], "the run covers apa7"),
])
def test_bad_reports_are_explained(change, message):
    report = copy.deepcopy(_report())
    change(report)
    assert any(message in p for p in problems("citation-verification--m.json", report))


def test_bad_file_name_is_explained():
    assert any("name the file" in p for p in problems("My Run.json", _report()))
