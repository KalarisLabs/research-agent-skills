"""Result files in benchmarks/community must be complete, valid runs with nothing private in them."""

import copy
import io
import json
import re
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmarks" / "task_evals"))
import matrix  # noqa: E402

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


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, timeout=60)


def tasks_at(commit: str, skill: str, folder: Path) -> set[str] | None:
    """Ids of the tasks a skill had at a commit on main, so later changes never break an old file.

    None if this clone has no full history. Raises LookupError if the commit is not on main.
    """
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise LookupError(commit)
    if _git("merge-base", "--is-ancestor", commit, "origin/main").returncode:
        shallow = _git("rev-parse", "--is-shallow-repository").stdout.strip() != b"false"
        if shallow or _git("rev-parse", "--verify", "origin/main").returncode:
            return None
        raise LookupError(commit)
    files = _git("archive", "--format=tar", commit, "benchmarks/task_evals/heldout.json", f"evals/{skill}")
    if files.returncode:  # the skill had no evals then
        return set()
    with tarfile.open(fileobj=io.BytesIO(files.stdout)) as tar:
        tar.extractall(folder, filter="data")
    tasks, _ = matrix.load_tasks(folder / "benchmarks" / "task_evals" / "heldout.json", folder / "evals")
    return {t["id"] for t in tasks if t["skill"] == skill}


def problems(name: str, report: dict) -> list[str]:
    """Everything that stops a result file from being accepted, apart from the tasks at its commit."""
    out = []
    match = re.fullmatch(r"([a-z0-9-]+?)--([a-z0-9._-]+)\.json", name)
    if not match:
        out.append("name the file <skill>--<model>.json, in lower case")
    if "commit" in report and not report["commit"]:
        out.append("the commit is unknown; run 'git fetch origin main', then run the benchmark again")
    for key in ("date", "commit", "weak", "trials", "tasks", "validity", "results"):
        if not report.get(key) and not (key == "commit" and key in report):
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
    if report.get("frontier") or any(r["model"] not in report["weak"] for r in rows):
        out.append("the file has results for a second model; run it again without --frontier")
    for model in report["weak"]:
        seen = {(r["condition"], r["id"], r["trial"]) for r in rows if r["model"] == model}
        ids = {i for _, i, _ in seen}
        wanted = {(c, i, t) for c in CONDITIONS for i in ids for t in range(report["trials"])}
        if len(ids) != report["tasks"] or not wanted <= seen:
            out.append(f"{model}: results are missing; every task needs all its runs, with the skill and without it")
    if PRIVATE.search(json.dumps(report)):
        out.append("the file contains a web address, a path, an email address or a key; use --base-url, not MODEL@URL")
    return out


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_community_result_is_acceptable(path, tmp_path):
    report = json.loads(path.read_text(encoding="utf-8"))
    assert problems(path.name, report) == []
    try:
        expected = tasks_at(report["commit"], path.name.split("--")[0], tmp_path)
    except LookupError:
        pytest.fail(f"commit {report['commit']} is not on main; run it on an unchanged copy of main")
    if expected is not None:
        assert {r["id"] for r in report["results"]} == expected, "the file must cover every task of the skill"


def _has_history() -> bool:
    return not _git("rev-parse", "--verify", "origin/main").returncode and \
        _git("rev-parse", "--is-shallow-repository").stdout.strip() == b"false"


@pytest.mark.skipif(not _has_history(), reason="needs origin/main and the full history")
def test_tasks_come_from_the_recorded_commit(tmp_path):
    commit = _git("rev-parse", "origin/main").stdout.decode().strip()
    ids = tasks_at(commit, "citation-verification", tmp_path)
    assert ids and all(isinstance(i, str) for i in ids)
    assert tasks_at(commit, "no-such-skill", tmp_path) == set()
    with pytest.raises(LookupError):
        tasks_at("0" * 40, "citation-verification", tmp_path)


def _report() -> dict:
    rows = [{"model": "openai-compat:m", "condition": c, "id": i, "skill": "citation-verification", "trial": t,
             "error": False, "passed": True} for c in sorted(CONDITIONS) for i in ("cv-1", "cv-2") for t in range(2)]
    return {"date": "2027-01-02", "commit": "a" * 40, "weak": ["openai-compat:m"], "trials": 2, "tasks": 2,
            "task_options": [], "validity": {"valid": True, "calls": 8, "errored_calls": 0}, "results": rows}


def test_a_good_report_passes():
    assert problems("citation-verification--m.json", _report()) == []


@pytest.mark.parametrize(("change", "message"), [
    (lambda r: r.pop("commit"), "'commit' is missing"),
    (lambda r: r.update(commit=None), "git fetch origin main"),
    (lambda r: r.update(frontier="claude-opus-5-6"), "without --frontier"),
    (lambda r: r["results"].append({**r["results"][0], "model": "x"}), "without --frontier"),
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
    text = f"failed: {secret}"
    report["results"][0][field] = [text] if field == "skipped_checks" else text
    assert any("web address" in p for p in problems("citation-verification--m.json", report))


def test_a_page_that_could_not_be_reached_is_allowed_without_its_address():
    report = _report()
    report["results"][0]["skipped_checks"] = ["url: 1 inconclusive"]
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
