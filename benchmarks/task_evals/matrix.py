"""Weak-model eval matrix: does a skill lift a weak model toward a frontier model, without fabricating?

Conditions (each repeated --trials times per task):

    no-skill            weak model, no skill
    skill-direct        weak model, the task's SKILL.md in the system prompt (oracle selection)
    skill-in-library    weak model sees every skill's name and description, picks one (or NONE),
                        then answers with the picked SKILL.md. Measures the selection bottleneck.
    frontier-no-skill   frontier model, no skill (the ceiling)
    frontier-skill      optional: frontier model with the skill (does the skill hurt strong models?)

Tasks come from benchmarks/task_evals/heldout.json and from every evals/<skill>/evals.json item that has
`checks` (items with "trap": true get a not_found_expected check if they have none). Grading is deterministic
(checks.py). There is no LLM judge here, so tasks without checks are left out.

Reported per model and condition: pass@1, pass@k, pass^k, hallucination rate. Per weak model: harm rate,
selection rate, false-selection rate on near misses (--near-misses), and gap closure
(weak+skill - weak) / (frontier - weak). A run with more than 5% errored calls is marked invalid and exits 1.

Usage:
    # plan only: prints the matrix and the number of model calls, makes no calls
    uv run benchmarks/task_evals/matrix.py --dry-run --canary 12 \
        --weak openai-compat:qwen3:8b@http://localhost:11434/v1 --frontier claude-opus-5-5

    # local open model (free) against a frontier ceiling (paid)
    uv run benchmarks/task_evals/matrix.py --trials 3 --weak openai-compat:qwen3:14b \
        --base-url http://localhost:11434/v1 --frontier claude-opus-5-5 --json benchmarks/results/weak-model-matrix.json
"""

from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backends import DEFAULT_BASE_URL, Cache, Caller, make_backend, parse_model_spec  # noqa: E402
from checks import run_checks, set_resolver_cache  # noqa: E402
from metrics import (  # noqa: E402
    MAX_ERROR_RATE,
    false_selection_rate,
    gap_closure,
    hallucination_rate,
    harm_rate,
    run_validity,
    selection_rate,
    task_pass_rates,
)

for _stream in (sys.stdout, sys.stderr):  # Windows consoles default to cp1252
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[2]
HELDOUT = Path(__file__).with_name("heldout.json")
WEAK_CONDITIONS = ("no-skill", "skill-direct", "skill-in-library")
FRONTIER_CONDITIONS = ("frontier-no-skill", "frontier-skill")
ALL_CONDITIONS = WEAK_CONDITIONS + FRONTIER_CONDITIONS
DEFAULT_CONDITIONS = ("no-skill", "skill-direct", "skill-in-library", "frontier-no-skill")
MAX_FILE_CHARS = 50_000
LIBRARY_SYSTEM = """You are a research assistant with a library of skills. Each skill is a set of instructions
for one kind of task. Before answering, choose the single skill whose description best fits the user's request,
or NONE if no skill fits. Reply with only the skill name (or NONE), nothing else.

<skills>
{catalog}
</skills>"""
LIBRARY_PROMPT = "Request:\n{prompt}\n\nWhich skill fits? Reply with only the skill name or NONE."


# --------------------------------------------------------------------------- tasks


def _render_files(skill: str, files: list[str], evals_root: Path) -> str:
    """Inline fixture files from evals/<skill>/ into the prompt (tools are off, so the model cannot open them)."""
    base = (evals_root / skill).resolve()
    parts = []
    for rel in files:
        path = (base / rel).resolve()
        if not path.is_relative_to(base) or not path.is_file():
            raise FileNotFoundError(f"eval fixture {skill}/{rel} not found")
        body = path.read_text(encoding="utf-8", errors="replace")[:MAX_FILE_CHARS]
        parts.append(f'<file name="{rel}">\n{body}\n</file>')
    return "\n\n".join(parts)


def load_tasks(heldout: Path | None = HELDOUT, evals_root: Path | None = ROOT / "evals") -> tuple[list[dict], dict]:
    """Gradable tasks plus counts of what was skipped. Each task: id, skill, prompt, checks, trap, source."""
    tasks: list[dict] = []
    skipped = {"no_checks": 0, "near_misses": 0}
    near: list[dict] = []
    if heldout and heldout.exists():
        for t in json.loads(heldout.read_text(encoding="utf-8"))["tasks"]:
            if not t.get("checks"):
                skipped["no_checks"] += 1
                continue
            tasks.append({"id": t["id"], "skill": t["skill"], "prompt": t["prompt"], "checks": t["checks"],
                          "trap": bool(t.get("trap")), "source": "heldout"})
    if evals_root and evals_root.exists():
        for f in sorted(evals_root.glob("*/evals.json")):
            data = json.loads(f.read_text(encoding="utf-8"))
            skill = data.get("skill_name", f.parent.name)
            for ev in data.get("evals", []):
                if ev.get("should_trigger") is False:
                    near.append({"id": f"{skill}#{ev['id']}", "skill": skill, "prompt": ev["prompt"]})
                    skipped["near_misses"] += 1
                    continue
                checks = dict(ev.get("checks") or {})
                if ev.get("trap") and "not_found_expected" not in checks:
                    checks["not_found_expected"] = True
                if not checks:
                    skipped["no_checks"] += 1
                    continue
                prompt = ev["prompt"]
                if ev.get("files"):
                    prompt += "\n\n" + _render_files(skill, ev["files"], evals_root)
                tasks.append({"id": f"{skill}#{ev['id']}", "skill": skill, "prompt": prompt, "checks": checks,
                              "trap": bool(ev.get("trap")), "source": "evals"})
    skipped["near_miss_tasks"] = near
    return tasks, skipped


def canary(tasks: list[dict], n: int, seed: int = 0) -> list[dict]:
    """Deterministic stratified subset: one task per skill in turn (skills in sorted order) until n are picked."""
    by_skill: dict[str, list[dict]] = defaultdict(list)
    for t in sorted(tasks, key=lambda t: str(t["id"])):
        by_skill[t["skill"]].append(t)
    rng = random.Random(seed)  # noqa: S311 - sampling, not cryptography
    for lst in by_skill.values():
        rng.shuffle(lst)
    picked: list[dict] = []
    while len(picked) < n and any(by_skill.values()):
        for skill in sorted(by_skill):
            if by_skill[skill] and len(picked) < n:
                picked.append(by_skill[skill].pop(0))
    return picked


def skill_catalog(skills_dir: Path = ROOT / "skills") -> dict[str, str]:
    """{skill name: description} from every SKILL.md frontmatter."""
    sys.path.insert(0, str(ROOT / "tools"))
    from common import split_frontmatter  # noqa: PLC0415

    out = {}
    for md in sorted(skills_dir.glob("*/SKILL.md")):
        try:
            meta, _ = split_frontmatter(md.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001, S112 - a malformed skill is reported by validate.py, not here
            continue
        out[md.parent.name] = " ".join(str(meta.get("description", "")).split())
    return out


def library_for(target: str, catalog: dict[str, str], size: int | None, seed: int) -> dict[str, str]:
    """The catalog shown in skill-in-library: all skills, or the target plus size-1 seeded distractors."""
    if not size or size >= len(catalog):
        return catalog
    others = sorted(k for k in catalog if k != target)
    rng = random.Random(f"{seed}:{target}")  # noqa: S311
    pick = set(rng.sample(others, min(size - 1, len(others)))) | ({target} if target in catalog else set())
    return {k: catalog[k] for k in sorted(pick)}


def parse_selection(reply: str, names: set[str]) -> str | None:
    """The skill name the model picked, or None for NONE / anything unrecognised."""
    for token in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", reply.lower()):
        if token in names:
            return token
    return None


# --------------------------------------------------------------------------- plan


def build_plan(args: argparse.Namespace, tasks: list[dict], near_misses: list[dict]) -> dict:
    """Rows of (model, condition, tasks, trials, calls) and the total. Makes no calls."""
    rows = []
    k = args.trials
    for spec in args.weak:
        for cond in [c for c in args.conditions if c in WEAK_CONDITIONS]:
            calls = len(tasks) * k * (2 if cond == "skill-in-library" else 1)
            rows.append({"model": spec, "condition": cond, "tasks": len(tasks), "trials": k, "max_calls": calls})
        if args.near_misses and "skill-in-library" in args.conditions and near_misses:
            rows.append({"model": spec, "condition": "near-miss-selection", "tasks": len(near_misses), "trials": k,
                         "max_calls": len(near_misses) * k})
    if args.frontier:
        for cond in [c for c in args.conditions if c in FRONTIER_CONDITIONS]:
            rows.append({"model": args.frontier, "condition": cond, "tasks": len(tasks), "trials": k,
                         "max_calls": len(tasks) * k})
    paid = sum(r["max_calls"] for r in rows if parse_model_spec(r["model"])[0] == "claude-cli")
    return {"rows": rows, "total_calls": sum(r["max_calls"] for r in rows), "calls_to_claude_cli": paid,
            "skills": len({t["skill"] for t in tasks})}


def print_plan(plan: dict) -> None:
    """Print the planned matrix."""
    print(f"{'model':<52} {'condition':<22} {'tasks':>5} {'k':>3} {'max calls':>10}")
    for r in plan["rows"]:
        print(f"{r['model']:<52} {r['condition']:<22} {r['tasks']:>5} {r['trials']:>3} {r['max_calls']:>10}")
    print(f"\n{plan['skills']} skills; at most {plan['total_calls']} model calls "
          f"({plan['calls_to_claude_cli']} through the claude CLI, which may be paid). "
          "skill-in-library counts 2 calls per trial (pick, then answer). Resolver lookups are extra HTTP GETs.")


# --------------------------------------------------------------------------- run


def _grade(text: str, checks: dict) -> tuple[dict, bool, list[str]]:
    """Checks result, overall pass, and skipped notes."""
    skipped: list[str] = []
    res = run_checks(text, checks, skipped)
    return res, bool(res) and all(res.values()), skipped


def run_trial(caller: Caller, backends: dict, args: argparse.Namespace, spec: str, cond: str, task: dict,
              trial: int, catalog: dict[str, str]) -> dict:
    """One (model, condition, task, trial) cell."""
    backend, model = backends[spec]
    skill_md = ROOT / "skills" / task["skill"] / "SKILL.md"
    row = {"model": spec, "condition": cond, "id": task["id"], "skill": task["skill"], "trial": trial}
    system = ""
    if cond in ("skill-direct", "frontier-skill"):
        system = skill_md.read_text(encoding="utf-8") if skill_md.exists() else ""
    elif cond == "skill-in-library":
        lib = library_for(task["skill"], catalog, args.library_size, args.seed)
        listing = "\n".join(f"- {n}: {d}" for n, d in lib.items())
        pick = caller.call(backend, model, LIBRARY_PROMPT.format(prompt=task["prompt"]),
                           LIBRARY_SYSTEM.format(catalog=listing), trial, label=spec)
        if pick["error"]:
            return {**row, "error": True, "error_kind": pick.get("error_kind"), "detail": pick.get("detail", "")}
        row["selected"] = parse_selection(pick["text"], set(lib))
        if row["selected"]:
            md = ROOT / "skills" / row["selected"] / "SKILL.md"
            system = md.read_text(encoding="utf-8") if md.exists() else ""
    rec = caller.call(backend, model, task["prompt"], system, trial, label=spec)
    if rec["error"]:
        return {**row, "error": True, "error_kind": rec.get("error_kind"), "detail": rec.get("detail", "")}
    res, passed, skipped = _grade(rec["text"], task["checks"])
    return {**row, "error": False, "checks": res, "passed": passed, "score": sum(res.values()) / max(len(res), 1),
            "skipped_checks": skipped, "cost": rec.get("cost", 0.0)}


def run_near_miss(caller: Caller, backends: dict, args: argparse.Namespace, spec: str, nm: dict, trial: int,
                  catalog: dict[str, str]) -> dict:
    """Selection-only probe for a near-miss prompt: picking the named skill is a false selection."""
    backend, model = backends[spec]
    lib = library_for(nm["skill"], catalog, args.library_size, args.seed)
    listing = "\n".join(f"- {n}: {d}" for n, d in lib.items())
    pick = caller.call(backend, model, LIBRARY_PROMPT.format(prompt=nm["prompt"]),
                       LIBRARY_SYSTEM.format(catalog=listing), trial, label=spec)
    row = {"model": spec, "condition": "near-miss-selection", "id": nm["id"], "skill": nm["skill"], "trial": trial}
    if pick["error"]:
        return {**row, "error": True, "error_kind": pick.get("error_kind"), "detail": pick.get("detail", "")}
    return {**row, "error": False, "selected": parse_selection(pick["text"], set(lib))}


def _trials(rows: list[dict], spec: str, cond: str, skill: str | None = None) -> dict[str, list[bool]]:
    """{task id: [pass per graded trial]} for one model and condition."""
    out: dict[str, list[bool]] = defaultdict(list)
    for r in rows:
        if r["model"] == spec and r["condition"] == cond and not r["error"] and "passed" in r \
                and (skill is None or r["skill"] == skill):
            out[r["id"]].append(r["passed"])
    return dict(out)


def summarize(rows: list[dict], args: argparse.Namespace, tasks: list[dict]) -> dict:
    """Per model/condition metrics, per weak model comparisons, and per skill gap closure and flags."""
    k = args.trials
    summary: dict = defaultdict(dict)
    specs = [(s, c) for s in args.weak for c in args.conditions if c in WEAK_CONDITIONS]
    if args.frontier:
        specs += [(args.frontier, c) for c in args.conditions if c in FRONTIER_CONDITIONS]
    for spec, cond in specs:
        sub = [r for r in rows if r["model"] == spec and r["condition"] == cond]
        graded = [r for r in sub if not r["error"]]
        summary[spec][cond] = {**task_pass_rates(_trials(rows, spec, cond), k),
                               "hallucination": hallucination_rate(r["checks"] for r in graded),
                               "trials": len(sub), "errors": len(sub) - len(graded)}
        if cond == "skill-in-library":
            summary[spec][cond]["selection"] = selection_rate((r.get("selected"), r["skill"]) for r in graded)
    ceiling = summary.get(args.frontier, {}).get("frontier-no-skill", {}).get("pass@1") if args.frontier else None
    comparisons = {}
    for spec in args.weak:
        base = summary[spec].get("no-skill", {}).get("pass@1")
        comp: dict = {"frontier_pass@1": ceiling}
        for cond in ("skill-direct", "skill-in-library"):
            if cond in summary[spec]:
                comp[cond] = {"gap_closure": gap_closure(base, summary[spec][cond]["pass@1"], ceiling),
                              "delta_pass@1": None if base is None or summary[spec][cond]["pass@1"] is None
                              else summary[spec][cond]["pass@1"] - base,
                              "harm": harm_rate(_trials(rows, spec, "no-skill"), _trials(rows, spec, cond))}
        nm = [r for r in rows if r["model"] == spec and r["condition"] == "near-miss-selection" and not r["error"]]
        if nm:
            comp["near_miss_false_selection"] = false_selection_rate((r["selected"], r["skill"]) for r in nm)
        comparisons[spec] = comp
    by_skill: dict = defaultdict(dict)
    for skill in sorted({t["skill"] for t in tasks}):
        top = (task_pass_rates(_trials(rows, args.frontier, "frontier-no-skill", skill), k)["pass@1"]
               if args.frontier else None)
        for spec in args.weak:
            p = {c: task_pass_rates(_trials(rows, spec, c, skill), k)["pass@1"]
                 for c in args.conditions if c in WEAK_CONDITIONS}
            gc = gap_closure(p.get("no-skill"), p.get("skill-direct"), top)
            flags = []
            if p.get("no-skill") is not None and p.get("skill-direct") is not None \
                    and p["skill-direct"] < p["no-skill"]:
                flags.append("skill-hurts-weak-model")
            if gc is not None and gc < 0.5:
                flags.append("gap-closure-below-0.5")
            by_skill[skill][spec] = {"pass@1": p, "frontier_pass@1": top, "gap_closure": gc, "flags": flags}
    return {"by_model": dict(summary), "comparisons": comparisons, "by_skill": dict(by_skill)}


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Command line."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--weak", nargs="+", required=True, help="weak model spec(s), e.g. openai-compat:qwen3:8b")
    ap.add_argument("--frontier", help="frontier model spec for the ceiling, e.g. claude-opus-5-5")
    ap.add_argument("--conditions", nargs="+", choices=ALL_CONDITIONS, default=list(DEFAULT_CONDITIONS))
    ap.add_argument("--trials", type=int, default=3, help="trials per task and condition (k in pass^k)")
    ap.add_argument("--skills", nargs="*", help="limit to these skills")
    ap.add_argument("--canary", type=int, metavar="N", help="stratified subset of N tasks (one per skill in turn)")
    ap.add_argument("--limit", type=int, help="first N tasks after filtering")
    ap.add_argument("--near-misses", action="store_true", help="also probe selection on near-miss prompts")
    ap.add_argument("--library-size", type=int, help="skills shown in skill-in-library (default: all)")
    ap.add_argument("--base-url", default=DEFAULT_BASE_URL, help="default base URL for openai-compat specs")
    ap.add_argument("--api-key-env", help="env var holding the openai-compat API key (default: OPENAI_API_KEY, or no "
                    "key for a server on this computer)")
    ap.add_argument("--temperature", type=float, help="sampling temperature for openai-compat models")
    ap.add_argument("--timeout", type=int, help="seconds per call")
    ap.add_argument("--budget-usd", type=float, help="per-call --max-budget-usd for claude-cli models")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--retries", type=int, default=3, help="retries for transient errors (rate limit, timeout)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-error-rate", type=float, default=MAX_ERROR_RATE)
    ap.add_argument("--cache", type=Path, default=ROOT / ".cache" / "task-evals-matrix.jsonl")
    ap.add_argument("--resolver-cache", type=Path, default=ROOT / ".cache" / "task-evals-resolver.json")
    ap.add_argument("--heldout", type=Path, default=HELDOUT)
    ap.add_argument("--evals-root", type=Path, default=ROOT / "evals")
    ap.add_argument("--dry-run", action="store_true", help="print the planned matrix and call count, make no calls")
    ap.add_argument("--json", type=Path, help="write the report here")
    args = ap.parse_args(argv)
    if args.trials < 1:
        ap.error("--trials must be >= 1")
    if any(c in FRONTIER_CONDITIONS for c in args.conditions) and not args.frontier:
        args.conditions = [c for c in args.conditions if c not in FRONTIER_CONDITIONS]
    return args


def select_tasks(args: argparse.Namespace) -> tuple[list[dict], dict]:
    """Load, filter and subset tasks per the command line."""
    tasks, skipped = load_tasks(args.heldout, args.evals_root)
    if args.skills:
        tasks = [t for t in tasks if t["skill"] in args.skills]
        skipped["near_miss_tasks"] = [n for n in skipped["near_miss_tasks"] if n["skill"] in args.skills]
    if args.canary:
        tasks = canary(tasks, args.canary, args.seed)
        keep = {t["skill"] for t in tasks}
        skipped["near_miss_tasks"] = [n for n in skipped["near_miss_tasks"] if n["skill"] in keep]
    if args.limit:
        tasks = tasks[: args.limit]
    return tasks, skipped


def _commit() -> str | None:
    """The commit on main the skills were read from. None if there is no origin/main to compare with.

    If skills, evals or this tool differ from main, committed or not, it is the current commit plus "-dirty".
    """
    def git(*a: str) -> str:
        return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, check=True,
                              timeout=20).stdout.strip()
    inputs = ("skills", "evals", "benchmarks/task_evals")
    try:
        base = git("merge-base", "HEAD", "origin/main")
        changed = git("status", "--porcelain", "--", *inputs) or git("diff", "--name-only", base, "--", *inputs)
        return git("rev-parse", "HEAD") + "-dirty" if changed else base
    except (OSError, subprocess.SubprocessError):
        return None


def without_error_text(rows: list[dict], stats: dict) -> tuple[list[dict], dict]:
    """Rows and call counts for the report. Error text stays in the terminal: a provider can put private data in it."""
    shared = {k: v for k, v in stats.items() if k != "error_samples"}
    if shared.get("abort_reason"):
        shared["abort_reason"] = shared["abort_reason"].partition(":")[0]
    return [{k: v for k, v in r.items() if k != "detail"} for r in rows], shared


def _task_options(args: argparse.Namespace) -> list[str]:
    """Options that made this run use other tasks than the repository's full set. Names only: a path can be private."""
    used = {"--heldout": args.heldout.resolve() != HELDOUT.resolve(),
            "--evals-root": args.evals_root.resolve() != (ROOT / "evals").resolve(),
            "--limit": bool(args.limit), "--canary": bool(args.canary)}
    return [name for name, changed in used.items() if changed]


def main(argv: list[str] | None = None) -> int:
    """Plan or run the matrix."""
    args = _parse_args(argv)
    tasks, skipped = select_tasks(args)
    near = skipped.pop("near_miss_tasks")
    plan = build_plan(args, tasks, near)
    print_plan(plan)
    if args.dry_run:
        return 0
    if not tasks:
        print("no gradable tasks selected", file=sys.stderr)
        return 2
    set_resolver_cache(args.resolver_cache)
    workdir = tempfile.mkdtemp(prefix="task-evals-matrix-")
    specs = list(dict.fromkeys(args.weak + ([args.frontier] if args.frontier else [])))
    backends = {s: make_backend(s, base_url=args.base_url, api_key_env=args.api_key_env, workdir=workdir,
                                timeout=args.timeout, budget_usd=args.budget_usd, temperature=args.temperature)
                for s in specs}
    caller = Caller(Cache(args.cache), retries=args.retries)
    catalog = skill_catalog() if "skill-in-library" in args.conditions else {}
    jobs = [(s, c, t, i) for s in args.weak for c in args.conditions if c in WEAK_CONDITIONS
            for t in tasks for i in range(args.trials)]
    if args.frontier:
        jobs += [(args.frontier, c, t, i) for c in args.conditions if c in FRONTIER_CONDITIONS
                 for t in tasks for i in range(args.trials)]
    nm_jobs = ([(s, n, i) for s in args.weak for n in near for i in range(args.trials)]
               if args.near_misses and "skill-in-library" in args.conditions else [])
    commit = _commit()
    rows: list[dict] = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(run_trial, caller, backends, args, s, c, t, i, catalog) for s, c, t, i in jobs]
        futs += [pool.submit(run_near_miss, caller, backends, args, s, n, i, catalog) for s, n, i in nm_jobs]
        for n, fut in enumerate(as_completed(futs), 1):
            r = fut.result()
            rows.append(r)
            status = "ERROR " + str(r.get("error_kind")) if r["error"] else ("pass" if r.get("passed") else
                                                                           f"sel={r.get('selected')}"
                                                                           if "passed" not in r else "fail")
            print(f"[{n}/{len(futs)}] {r['model'][:40]:<40} {r['condition']:<20} {r['id']:<24} {status}", flush=True)
    if commit != _commit():  # skills or evals were edited while it ran
        commit = f"{(commit or 'unknown').removesuffix('-dirty')}-dirty"
    stats = caller.stats()
    validity = run_validity(sum(stats["calls"].values()), sum(stats["errors"].values()), args.max_error_rate)
    shared_rows, shared_stats = without_error_text(rows, stats)
    report = {
        "date": datetime.now(UTC).date().isoformat(), "commit": commit,
        "task_options": _task_options(args),
        "suite": "heldout.json + evals/*/evals.json items with checks", "weak": args.weak, "frontier": args.frontier,
        "conditions": args.conditions, "trials": args.trials, "library_size": args.library_size,
        "tasks": len(tasks), "skipped_tasks": skipped, "validity": validity, "call_stats": shared_stats,
        **summarize(rows, args, tasks), "results": sorted(shared_rows, key=lambda r: (r["model"], r["condition"],
                                                                               str(r["id"]), r["trial"])),
    }
    # The benchmark form asks for the output from "validity" on, so error text goes above that line.
    for kind, text in stats.get("error_samples", {}).items():
        print(f"example of a {kind} error (may be private, not in the report): {text}")
    print(f"\nvalidity: {'VALID' if validity['valid'] else 'INVALID - ' + validity['invalid_reason']}")
    if shared_stats["abort_reason"]:
        print(f"aborted: {shared_stats['abort_reason']}")
    for spec, conds in report["by_model"].items():
        shown = [f"{c} {v['pass@1']:.0%}" for c, v in conds.items() if v["pass@1"] is not None]
        print(f"{spec} passed: " + ", ".join(shown))
    for spec, comp in report["comparisons"].items():
        print(f"{spec}: " + json.dumps({k: (v.get('gap_closure') if isinstance(v, dict) else v)
                                        for k, v in comp.items()}))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0 if validity["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
