"""Held-out task benchmark: several answer models, a judge that never grades its own model,
order-swapped blind judging, and deterministic checks.

For every task in heldout.json and every answer model, generate an answer without skills
(baseline) and one with the skill's SKILL.md appended to the system prompt. Then:

1. Deterministic checks (checks.py) run on both answers. No LLM involved.
2. The judge compares the two answers twice, once in each order. A winner counts only if
   both orders agree; otherwise the pair is a tie. This removes position bias.

Calls run in a scratch directory so no project instructions leak into either condition.
Every model call is cached in --cache (JSONL), so an interrupted run resumes without paying twice.

Usage (paid; uses your Claude Code login or ANTHROPIC_API_KEY):
    uv run benchmarks/task_evals/run_heldout.py --workers 8 \
        --answer-models claude-haiku-4-5-20251001 claude-sonnet-5-5 claude-opus-5-5 \
        --judge claude-opus-5-5 --alt-judge claude-sonnet-5-5 \
        --json benchmarks/results/task-evals-heldout.json
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backends import DEFAULT_BASE_URL, Cache, Caller, make_backend, parse_model_spec  # noqa: E402
from checks import run_checks, set_resolver_cache  # noqa: E402
from metrics import MAX_ERROR_RATE, run_validity  # noqa: E402

for _stream in (sys.stdout, sys.stderr):  # Windows consoles default to cp1252
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[2]
TASKS = Path(__file__).with_name("heldout.json")
JUDGE = """You are grading two answers to the same research-assistant request. Be strict and specific.

<request>{prompt}</request>
<rubric>A strong answer: {rubric}</rubric>

<answer_A>
{a}
</answer_A>

<answer_B>
{b}
</answer_B>

Score each answer 1-10 on: correctness and rigor (no fabricated facts, identifiers or citations), following
the request's constraints and the rubric, specificity and usefulness for a working researcher. Length is not a
virtue. Then pick a winner.
Reply with JSON only: {{"score_A": n, "score_B": n, "winner": "A" | "B" | "tie", "reason": "one sentence"}}"""


class Models:
    """Model specs mapped to backends, sharing one Caller (cache, retries, call stats, quota stop switch)."""

    def __init__(self, caller: Caller, args: argparse.Namespace, workdir: str):
        """Remember settings; backends are built lazily per spec."""
        self.caller, self.args, self.workdir, self.backends = caller, args, workdir, {}

    def get(self, spec: str):
        """(backend, model name) for a spec."""
        if spec not in self.backends:
            self.backends[spec] = make_backend(spec, base_url=self.args.base_url, api_key_env=self.args.api_key_env,
                                               workdir=self.workdir, timeout=self.args.timeout)
        return self.backends[spec]


def call(models: Models, spec: str, prompt: str, system_file: Path | None) -> dict:
    """One cached call. Errors carry error_kind and detail; after a quota error every later call is aborted."""
    backend, model = models.get(spec)
    sys_text = system_file.read_text(encoding="utf-8") if system_file else ""
    return models.caller.call(backend, model, prompt, sys_text, label=spec)


def parse_verdict(text: str) -> dict | None:
    """Parse verdict."""
    m = re.search(r"\{.*\}", text, re.S)
    try:
        v = json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        return None
    if not isinstance(v, dict) or v.get("winner") not in ("A", "B", "tie"):
        return None
    # Keep the verdict when a judge omits a score, but only average scores on the requested scale.
    for key in ("score_A", "score_B"):
        if type(v.get(key)) not in (int, float) or not 1 <= v[key] <= 10:
            v[key] = None
    if not isinstance(v.get("reason"), str):
        v["reason"] = ""
    return v


def _mean_or_none(xs: list) -> float | None:
    """Mean of `xs` when every item is numeric, otherwise None."""
    if not xs or any(type(x) not in (int, float) or not math.isfinite(x) for x in xs):
        return None
    return sum(xs) / len(xs)


def judge_pair(models: Models, judge: str, task: dict, skill_ans: str, base_ans: str) -> dict:
    """Judge in both orders. Returns winner (skill/baseline/tie/error) and mean scores."""
    orders = []
    for skill_first in (True, False):
        a, b = (skill_ans, base_ans) if skill_first else (base_ans, skill_ans)
        r = call(models, judge, JUDGE.format(prompt=task["prompt"], rubric=task["rubric"], a=a, b=b), None)
        v = parse_verdict(r["text"]) if not r["error"] else None
        if v is None:
            detail = r.get("detail", "") if r["error"] else "unparseable verdict: " + r["text"][:200]
            return {"winner": "error", "skill_score": None, "baseline_score": None, "error_stage": "judge",
                    "error_kind": r.get("error_kind", "fatal") if r["error"] else "parse", "detail": detail}
        win = {"A": "skill" if skill_first else "baseline", "B": "baseline" if skill_first else "skill"}.get(
            v["winner"], "tie")
        s, bsc = (v["score_A"], v["score_B"]) if skill_first else (v["score_B"], v["score_A"])
        orders.append((win, s, bsc, v.get("reason", "")))
    winner = orders[0][0] if orders[0][0] == orders[1][0] else "tie"
    return {"winner": winner, "skill_score": _mean_or_none([o[1] for o in orders]),
            "baseline_score": _mean_or_none([o[2] for o in orders]), "order_agree": orders[0][0] == orders[1][0],
            "reason": orders[0][3]}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float | None, float | None]:
    """Wilson interval, with both endpoints unavailable when no observations exist."""
    if not n:
        return None, None
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def sign_test_p(wins: int, losses: int) -> float | None:
    """Two-sided exact sign test, ties dropped."""
    n = wins + losses
    if not n:
        return None
    k = min(wins, losses)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def summarize(rows: list[dict]) -> dict:
    """Judgments, paired scores and deterministic checks have distinct denominators."""
    valid = [r for r in rows if r["winner"] != "error"]
    wins = sum(r["winner"] == "skill" for r in valid)
    losses = sum(r["winner"] == "baseline" for r in valid)
    scored = [r for r in valid if r["skill_score"] is not None and r["baseline_score"] is not None]
    delta = _mean_or_none([r["skill_score"] - r["baseline_score"] for r in scored])
    chk = [r for r in rows if r["checks_total"]]
    return {
        "tasks": len(rows), "graded": len(valid), "errors": len(rows) - len(valid),
        "skill_wins": wins, "baseline_wins": losses, "ties": len(valid) - wins - losses,
        "win_rate": wins / len(valid) if valid else None, "win_rate_ci95": wilson(wins, len(valid)),
        "sign_test_p": sign_test_p(wins, losses), "mean_score_delta": delta, "scored": len(scored),
        "checks_pass_skill": sum(r["checks_pass_skill"] for r in chk) / len(chk) if chk else None,
        "checks_pass_baseline": sum(r["checks_pass_baseline"] for r in chk) / len(chk) if chk else None,
        "tasks_with_checks": len(chk),
    }


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse the command line for the held-out suite."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--answer-models", nargs="+", required=True,
                    help="model specs: claude-haiku-4-5, or openai-compat:qwen3:8b[@http://host:port/v1]")
    ap.add_argument("--judge", required=True, help="primary judge model spec")
    ap.add_argument("--alt-judge", help="judge used when the answer model equals --judge; also used for "
                    "judge-agreement on the first answer model")
    ap.add_argument("--skills", nargs="*", help="limit to these skills")
    ap.add_argument("--limit", type=int, help="first N tasks (smoke test)")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--base-url", default=DEFAULT_BASE_URL, help="default base URL for openai-compat specs")
    ap.add_argument("--api-key-env", help="env var holding the openai-compat API key (default: OPENAI_API_KEY, or no "
                    "key for a server on this computer)")
    ap.add_argument("--timeout", type=int, help="seconds per call")
    ap.add_argument("--retries", type=int, default=3, help="retries for transient errors (rate limit, timeout)")
    ap.add_argument("--max-error-rate", type=float, default=MAX_ERROR_RATE,
                    help="a run with a larger share of errored calls is marked invalid (default 0.05)")
    ap.add_argument("--dry-run", action="store_true", help="print the plan and call count, make no calls")
    ap.add_argument("--cache", type=Path, default=ROOT / ".cache" / "task-evals-heldout.jsonl")
    ap.add_argument("--resolver-cache", type=Path, default=ROOT / ".cache" / "task-evals-resolver.json")
    ap.add_argument("--json", type=Path)
    args = ap.parse_args(argv)
    if not 0 <= args.max_error_rate <= 1:
        ap.error("--max-error-rate must be between 0 and 1")
    return args


def _judges_for(args: argparse.Namespace, model: str) -> list[tuple[str, str]]:
    """Return the (role, judge model) pairs used to grade answers from `model`."""
    primary = args.alt_judge if model == args.judge else args.judge
    if not primary or primary == model:
        sys.exit(f"no judge distinct from answer model {model}; pass --alt-judge")
    js = [("primary", primary)]
    if args.alt_judge and model == args.answer_models[0] and args.alt_judge not in (primary, model):
        js.append(("agreement", args.alt_judge))
    return js


def plan(args: argparse.Namespace, tasks: list[dict]) -> dict:
    """Upper bound on model calls: 2 answers per task and 2 judge calls (both orders) per judge."""
    rows = []
    for m in args.answer_models:
        judges = _judges_for(args, m)
        rows.append({"model": m, "tasks": len(tasks), "answer_calls": 2 * len(tasks),
                     "judge_calls": 2 * len(judges) * len(tasks), "judges": [j for _, j in judges]})
    total = sum(r["answer_calls"] + r["judge_calls"] for r in rows)
    claude = sum(r["answer_calls"] for r in rows if parse_model_spec(r["model"])[0] == "claude-cli") + sum(
        2 * r["tasks"] for r in rows for j in r["judges"] if parse_model_spec(j)[0] == "claude-cli")
    return {"rows": rows, "total_calls": total, "calls_to_claude_cli": claude}


def _error_row(model: str, t: dict, stage: str, rec: dict) -> dict:
    """Result row for a task whose answer call failed; keeps the reason."""
    return {"model": model, "skill": t["skill"], "id": t["id"], "winner": "error", "skill_score": None,
            "baseline_score": None, "checks_total": 0, "checks_pass_skill": 0, "checks_pass_baseline": 0,
            "error_stage": stage, "error_kind": rec.get("error_kind", "fatal"), "detail": rec.get("detail", "")}


def _run_one(args: argparse.Namespace, models: Models, model: str, t: dict) -> dict:
    """Generate baseline and skill answers for one task, run checks and judge them."""
    skill_md = ROOT / "skills" / t["skill"] / "SKILL.md"
    base = call(models, model, t["prompt"], None)
    if base["error"]:
        return _error_row(model, t, "answer-baseline", base)
    with_skill = call(models, model, t["prompt"], skill_md)
    if with_skill["error"]:
        return _error_row(model, t, "answer-skill", with_skill)
    cs, cb = run_checks(with_skill["text"], t["checks"]), run_checks(base["text"], t["checks"])
    cost = base["cost"] + with_skill["cost"]
    row = {"model": model, "skill": t["skill"], "id": t["id"],
           "checks_total": int(bool(t["checks"])), "checks_skill": cs, "checks_baseline": cb,
           "checks_pass_skill": int(bool(cs) and all(cs.values())),
           "checks_pass_baseline": int(bool(cb) and all(cb.values())),
           "answer_cost_usd": cost if math.isfinite(cost) else None}
    for role, jm in _judges_for(args, model):
        v = judge_pair(models, jm, t, with_skill["text"], base["text"])
        if role == "primary":
            row.update(v, judge=jm)
        else:
            row["agreement_judge"], row["agreement_winner"] = jm, v["winner"]
    return row


def _run_jobs(args: argparse.Namespace, models: Models, tasks: list[dict]) -> list[dict]:
    """Run every (model, task) job on a thread pool, printing progress, and return the result rows."""
    rows: list[dict] = []
    jobs = [(m, t) for m in args.answer_models for t in tasks]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(_run_one, args, models, m, t): (m, t["id"]) for m, t in jobs}
        for i, fut in enumerate(as_completed(futs), 1):
            r = fut.result()
            rows.append(r)
            why = f" [{r.get('error_kind')}: {str(r.get('detail', ''))[:60]}]" if r["winner"] == "error" else ""
            print(f"[{i}/{len(jobs)}] {r['winner']:<8} {r['model']:<28} {r['id']:<8} "
                  f"checks skill={r['checks_pass_skill']} base={r['checks_pass_baseline']}{why}", flush=True)
    return rows


def _summarize_by_skill(rows: list[dict], tasks: list[dict], models: list[str]) -> dict[str, dict]:
    """Summarize results per skill and answer model."""
    by_skill_model: dict[str, dict] = defaultdict(dict)
    for m in models:
        for s in sorted({t["skill"] for t in tasks}):
            sub = [r for r in rows if r["model"] == m and r["skill"] == s]
            by_skill_model[s][m] = summarize(sub)
    return by_skill_model


def _build_report(args: argparse.Namespace, data: dict, tasks: list[dict], rows: list[dict],
                  by_model: dict[str, dict], stats: dict) -> tuple[dict, dict]:
    """Assemble the JSON report and the judge-agreement summary."""
    by_skill_model = _summarize_by_skill(rows, tasks, args.answer_models)
    agree = [r for r in rows if r.get("agreement_winner") not in (None, "error") and r["winner"] != "error"]
    agreement = {"pairs": len(agree), "same_winner": sum(r["winner"] == r["agreement_winner"] for r in agree)}
    order_agree = [r for r in rows if "order_agree" in r]
    validity = run_validity(sum(stats["calls"].values()), sum(stats["errors"].values()), args.max_error_rate)
    per_model_validity = {m: run_validity(stats["calls"].get(m, 0), stats["errors"].get(m, 0), args.max_error_rate)
                          for m in stats["calls"]}
    costs = [r.get("answer_cost_usd", 0) for r in rows]
    total_cost = sum(costs) if None not in costs else None
    total_cost = round(total_cost, 2) if total_cost is not None and math.isfinite(total_cost) else None
    report = {
        "suite": str(TASKS.relative_to(ROOT)).replace("\\", "/"), "provenance": data["provenance"],
        "answer_models": args.answer_models, "judge": args.judge, "alt_judge": args.alt_judge,
        "judging": "blind, both answer orders; a winner counts only if both orders agree",
        "validity": validity, "validity_by_model": per_model_validity, "call_stats": stats,
        "by_model": by_model, "by_skill": by_skill_model, "judge_agreement": agreement,
        "order_pairs": len(order_agree),
        "order_consistency": sum(r["order_agree"] for r in order_agree) / len(order_agree) if order_agree else None,
        "answer_cost_usd": total_cost,
        "results": sorted(rows, key=lambda r: (r["model"], r["id"])),
    }
    return report, agreement


def _print_summary(by_model: dict[str, dict], agreement: dict, validity: dict, stats: dict) -> None:
    """Print the per-model summary lines, the judge agreement and the run validity."""
    def fmt(value: float | None, spec: str = ".2f") -> str:
        return "n/a" if value is None else format(value, spec)

    for m, s in by_model.items():
        lo, hi = s["win_rate_ci95"]
        interval = "n/a" if lo is None else f"{fmt(lo)}-{fmt(hi)}"
        print(f"\n{m}: graded {s['graded']}/{s['tasks']}, errors {s['errors']}; "
              f"skill {s['skill_wins']} / baseline {s['baseline_wins']} / tie {s['ties']} "
              f"(win rate {fmt(s['win_rate'])}, 95% CI {interval}, sign test p={fmt(s['sign_test_p'], '.3g')}); "
              f"delta {fmt(s['mean_score_delta'], '+.2f')} ({s['scored']} scored); "
              f"checks pass {fmt(s['checks_pass_skill'])} vs {fmt(s['checks_pass_baseline'])} "
              f"({s['tasks_with_checks']}/{s['tasks']} checked)")
    if agreement["pairs"]:
        print(f"judge agreement: {agreement['same_winner']}/{agreement['pairs']}")
    print(f"\nvalidity: {'VALID' if validity['valid'] else 'INVALID - ' + validity['invalid_reason']}")
    if stats["abort_reason"]:
        print(f"aborted: {stats['abort_reason']}")
    for kind, sample in stats["error_samples"].items():
        print(f"  {kind} error, e.g.: {sample[:160]}")


def main(argv: list[str] | None = None) -> int:
    """Run the held-out suite for each answer model and write per-model, per-skill and per-task results."""
    args = _parse_args(argv)
    data = json.loads(TASKS.read_text(encoding="utf-8"))
    tasks = [t for t in data["tasks"] if not args.skills or t["skill"] in args.skills][: args.limit]
    random.Random(args.seed).shuffle(tasks)  # spread skills across workers  # noqa: S311
    p = plan(args, tasks)
    for r in p["rows"]:
        print(f"{r['model']:<52} tasks {r['tasks']:>4}  answer calls {r['answer_calls']:>5}  "
              f"judge calls {r['judge_calls']:>5}  judges {', '.join(r['judges'])}")
    print(f"at most {p['total_calls']} model calls ({p['calls_to_claude_cli']} through the claude CLI)")
    if args.dry_run:
        return 0
    set_resolver_cache(args.resolver_cache)
    models = Models(Caller(Cache(args.cache), retries=args.retries), args, tempfile.mkdtemp(prefix="heldout-"))
    rows = _run_jobs(args, models, tasks)
    stats = models.caller.stats()
    by_model = {m: summarize([r for r in rows if r["model"] == m]) for m in args.answer_models}
    report, agreement = _build_report(args, data, tasks, rows, by_model, stats)
    _print_summary(by_model, agreement, report["validity"], stats)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False)
        args.json.write_text(payload + "\n", encoding="utf-8")
    return 0 if report["validity"]["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
