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
MAX_ERROR_RATE = 0.05  # fixed here, because a run can raise its own limit with --max-error-rate
KEYS = (r"\b(?:sk-|gh[a-z]_|github_pat_|glpat-|hf_|gsk_|xai-|r8_|nvapi-|pplx-|xox[a-z]-)[\w-]{8,}|\bAIza[\w-]{20,}"
        r"|\bAKIA[A-Z0-9]{12,}|\bBearer\s+[\w.~+/-]{8,}")
PRIVATE = re.compile(r"https?://|/Users/|/home/|[A-Z]:\\\\|[\w.+-]+@[\w-]+\.\w+|" + KEYS)


def model_names(spec: str) -> list[str]:
    """How a model spec may be written in a file name: openai-compat:org/Model:8b is model-8b or org-model-8b."""
    model = spec.removeprefix("openai-compat:").removeprefix("claude-cli:").lower()
    return [re.sub(r"[^a-z0-9._-]+", "-", m).strip("-") for m in (model.rsplit("/", 1)[-1], model)]


def problems(name: str, report: dict) -> list[str]:
    """Everything that stops a result file from being accepted."""
    out = []
    match = re.fullmatch(r"([a-z0-9-]+?)--([a-z0-9._-]+)\.json", name)
    if not match:
        out.append("name the file <skill>--<model>.json, in lower case")
    for key in ("date", "commit", "weak", "trials", "tasks", "validity", "results"):
        if not report.get(key):
            out.append(f"'{key}' is missing; send the file matrix.py wrote")
    if "task_options" not in report:
        out.append("'task_options' is missing; send the file matrix.py wrote")
    if out:
        return out
    if report["task_options"]:
        out.append(f"run it again without {', '.join(report['task_options'])}, so it covers all tasks of the skill")
    if str(report["commit"]).endswith("-dirty"):
        out.append("the run used changed skills or evals; run it on an unchanged copy of main")
    if len(report["weak"]) != 1:
        out.append("send one file for each model")
    elif match[2] not in model_names(report["weak"][0]):
        out.append(f"the run used {report['weak'][0]}; name the file {match[1]}--{model_names(report['weak'][0])[0]}.json")
    rows, validity = report["results"], report["validity"]
    calls, errored = validity.get("calls", 0), validity.get("errored_calls", 0)
    failed_rows = sum(bool(r["error"]) for r in rows)
    if not validity.get("valid") or errored > MAX_ERROR_RATE * calls or failed_rows > MAX_ERROR_RATE * len(rows):
        out.append("the run is not valid (more than 5% failed calls); run it again")
    skills = {r["skill"] for r in rows}
    if skills != {match[1]}:
        out.append(f"the file name says {match[1]} but the run covers {', '.join(sorted(skills))}")
    if not (ROOT / "skills" / match[1] / "SKILL.md").exists():
        out.append(f"there is no skill called {match[1]}")
    for model in report["weak"]:
        seen = {(r["condition"], r["id"], r["trial"]) for r in rows if r["model"] == model}
        ids = {i for _, i, _ in seen}
        wanted = {(c, i, t) for c in CONDITIONS for i in ids for t in range(report["trials"])}
        if len(ids) != report["tasks"] or not wanted <= seen:
            out.append(f"{model}: results are missing; every task needs all its runs, with the skill and without it")
    # skipped_checks may name a public page from the answer that could not be reached. Only its "https://" is allowed.
    visible = {**report, "results": [
        {**r, "skipped_checks": [re.sub(r"^url: https?://", "url: ", s) for s in r.get("skipped_checks", [])]}
        for r in rows]}
    if PRIVATE.search(json.dumps(visible)):
        out.append("the file contains a web address, a path, an email address or a key; use --base-url, not MODEL@URL")
    return out


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_community_result_is_acceptable(path):
    assert problems(path.name, json.loads(path.read_text(encoding="utf-8"))) == []


def _report() -> dict:
    rows = [{"model": "openai-compat:m", "condition": c, "id": i, "skill": "citation-verification", "trial": t,
             "error": False, "passed": True} for c in sorted(CONDITIONS) for i in ("cv-1", "cv-2") for t in range(2)]
    return {"date": "2027-01-02", "commit": "a" * 40, "weak": ["openai-compat:m"], "trials": 2, "tasks": 2,
            "task_options": [], "validity": {"valid": True, "calls": 8, "errored_calls": 0}, "results": rows}


def test_a_good_report_passes():
    assert problems("citation-verification--m.json", _report()) == []


@pytest.mark.parametrize(("change", "message"), [
    (lambda r: r.pop("commit"), "'commit' is missing"),
    (lambda r: r.update(commit="abc-dirty"), "unchanged copy"),
    (lambda r: r.update(validity={"valid": False}), "not valid"),
    (lambda r: r["validity"].update(errored_calls=1), "more than 5% failed calls"),  # valid under a raised limit
    (lambda r: r["results"][0].update(error=True), "more than 5% failed calls"),
    (lambda r: r["results"].pop(), "results are missing"),
    (lambda r: r.update(results=[x for x in r["results"] if x["trial"] == 0]), "results are missing"),
    (lambda r: r.update(results=[x for x in r["results"] if x["id"] == "cv-1"]), "results are missing"),
    (lambda r: r.update(weak=["openai-compat:other"]), "name the file citation-verification--other.json"),
    (lambda r: r["weak"].append("openai-compat:n"), "one file for each model"),
    (lambda r: r.pop("task_options"), "'task_options' is missing"),
    (lambda r: r.update(task_options=["--evals-root"]), "without --evals-root"),
    (lambda r: r["results"][0].update(detail="see http://10.0.0.5/v1"), "web address"),
    (lambda r: r["results"][0].update(detail="/Users/someone/x"), "web address"),
    (lambda r: [x.update(skill="apa7") for x in r["results"]], "the run covers apa7"),
])
def test_bad_reports_are_explained(change, message):
    report = copy.deepcopy(_report())
    change(report)
    assert any(message in p for p in problems("citation-verification--m.json", report))


@pytest.mark.parametrize("secret", [
    "sk-" + "a" * 12, "ghp_" + "a" * 12, "github_pat_" + "a" * 12, "hf_" + "a" * 12, "gsk_" + "a" * 12,
    "AIza" + "a" * 30, "AKIA" + "A" * 16, "Bearer " + "a" * 12, "me@example.org", "/Users/someone/x",
])
@pytest.mark.parametrize("field", ["detail", "skipped_checks"])
def test_private_text_is_refused_in_every_field(field, secret):
    report = _report()
    text = f"url: https://example.org/{secret} inconclusive" if field == "skipped_checks" else f"failed: {secret}"
    report["results"][0][field] = [text] if field == "skipped_checks" else text
    assert any("web address" in p for p in problems("citation-verification--m.json", report))


def test_a_public_page_that_could_not_be_reached_is_allowed():
    report = _report()
    report["results"][0]["skipped_checks"] = ["url: https://example.org/paper?id=1 inconclusive"]
    assert problems("citation-verification--m.json", report) == []


@pytest.mark.parametrize(("spec", "name"), [
    ("openai-compat:qwen3:8b", "qwen3-8b"), ("claude-haiku-5-5", "claude-haiku-5-5"),
    ("openai-compat:Qwen/Qwen3-8B", "qwen3-8b"), ("openai-compat:Qwen/Qwen3-8B", "qwen-qwen3-8b"),
])
def test_file_name_matches_the_model(spec, name):
    report = _report()
    report["weak"] = [spec]
    for row in report["results"]:
        row["model"] = spec
    assert problems(f"citation-verification--{name}.json", report) == []


def test_bad_file_name_is_explained():
    assert any("name the file" in p for p in problems("My Run.json", _report()))
