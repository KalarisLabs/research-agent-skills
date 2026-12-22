"""Task-outcome benchmark: do answers get better with the skill in context?

For each prompt in evals/<skill>/evals.json that should trigger the skill, generate two
answers with `claude -p`: one with no skills (baseline) and one with the skill's SKILL.md
appended to the system prompt. A separate judge call compares them blind (A/B order
randomized) against the eval's expected_output rubric.

This isolates the value of the skill's *instructions*. Scripts are not executed
(tools are disabled), so it understates skills whose value is in their code. Deterministic
script behavior is covered by the unit tests and domain benchmarks instead.

Usage (paid; uses your Claude Code login or ANTHROPIC_API_KEY):
    uv run benchmarks/task_evals/run.py --skills unslop-academic-writing citation-verification \
        --model claude-sonnet-5-5 --judge-model claude-opus-5-5 --json benchmarks/results/task-evals.json
    uv run benchmarks/task_evals/run.py --all-original --max-budget-usd 20
"""

from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backends import ClaudeCLIBackend  # noqa: E402
from metrics import MAX_ERROR_RATE, run_validity  # noqa: E402

for _stream in (sys.stdout, sys.stderr):  # Windows consoles default to cp1252
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[2]
JUDGE = """You are grading two answers to the same research-assistant request. Be strict and specific.

<request>{prompt}</request>
<rubric>A strong answer: {expected}</rubric>

<answer_A>
{a}
</answer_A>

<answer_B>
{b}
</answer_B>

Score each answer 1-10 on: correctness and rigor (no fabricated facts or citations), following
the rubric, specificity and usefulness for a working researcher. Then pick a winner.
Reply with JSON only: {{"score_A": n, "score_B": n, "winner": "A" | "B" | "tie", "reason": "one sentence"}}"""


def original_skills() -> set[str]:
    """Skills not imported from upstream (third_party/upstream-manifest.json)."""
    manifest = json.loads((ROOT / "third_party" / "upstream-manifest.json").read_text(encoding="utf-8"))
    imported = {e["name"] for e in manifest.get("skills", []) if isinstance(e, dict) and "name" in e}
    return {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")} - imported


class QuotaExhausted(RuntimeError):
    """The account hit a session, usage or credit limit; further calls would fail the same way."""


_CALLS = {"calls": 0, "errors": 0}


def claude(prompt: str, model: str | None, system_file: Path | None, budget: float | None,
           backend: ClaudeCLIBackend | None = None, retries: int = 2) -> str:
    """One `claude -p` call (tools off). Retries transient errors; raises QuotaExhausted on a quota error."""
    backend = backend or ClaudeCLIBackend(budget_usd=budget)
    system = system_file.read_text(encoding="utf-8") if system_file else ""
    comp = None
    for attempt in range(retries + 1):
        comp = backend.complete(model or "", prompt, system)
        if not comp.error or comp.error_kind != "transient" or attempt == retries:
            break
        time.sleep(10 * 2 ** attempt)
    _CALLS["calls"] += 1
    if comp.error:
        _CALLS["errors"] += 1
        if comp.error_kind == "quota":
            raise QuotaExhausted(comp.detail)
        raise RuntimeError(f"claude failed ({comp.error_kind}): {comp.detail[:300]}")
    return comp.text


def main() -> int:
    """Run the command-line interface."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skills", nargs="*", default=[])
    ap.add_argument("--all-original", action="store_true", help="every skill that has evals/<skill>/evals.json")
    ap.add_argument("--model", help="model answering the task")
    ap.add_argument("--judge-model", help="model grading (default: same as --model)")
    ap.add_argument("--max-budget-usd", type=float, help="per-call budget cap passed to claude")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--merge", action="store_true", help="merge into an existing --json report, replacing re-run tasks")
    ap.add_argument("--max-error-rate", type=float, default=MAX_ERROR_RATE,
                    help="a run with a larger share of errored calls is marked invalid and exits 1 (default 0.05)")
    ap.add_argument("--dry-run", action="store_true", help="list the prompts and the number of calls, make none")
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    rng = random.Random(args.seed)  # noqa: S311 - A/B order shuffling, not cryptography

    eval_files = sorted((ROOT / "evals").glob("*/evals.json"))
    wanted = original_skills() & {f.parent.name for f in eval_files} if args.all_original else set(args.skills)
    if not wanted:
        ap.error("pass --skills NAME ... or --all-original")
    jobs = []
    for f in eval_files:
        data = json.loads(f.read_text(encoding="utf-8"))
        if data["skill_name"] in wanted:
            jobs += [(data["skill_name"], ev) for ev in data["evals"] if ev.get("should_trigger", True)]
    print(f"{len(jobs)} prompts across {len({s for s, _ in jobs})} skills; {3 * len(jobs)} model calls "
          "(baseline, with skill, judge)")
    if args.dry_run:
        return 0
    backend = ClaudeCLIBackend(budget_usd=args.max_budget_usd)
    results, abort = [], ""
    for skill, ev in jobs:
        skill_md = ROOT / "skills" / skill / "SKILL.md"
        skill_is_a = rng.random() < 0.5
        if abort:
            v = {"score_A": None, "score_B": None, "winner": "error", "reason": f"not run: {abort}"[:300]}
            _CALLS["calls"] += 3
            _CALLS["errors"] += 3
        else:
            try:
                base = claude(ev["prompt"], args.model, None, args.max_budget_usd, backend)
                with_skill = claude(ev["prompt"], args.model, skill_md, args.max_budget_usd, backend)
                a, b = (with_skill, base) if skill_is_a else (base, with_skill)
                verdict_raw = claude(JUDGE.format(prompt=ev["prompt"], expected=ev["expected_output"], a=a, b=b),
                                     args.judge_model or args.model, None, args.max_budget_usd, backend)
                v = json.loads(re.search(r"\{.*\}", verdict_raw, re.S).group(0))
            except QuotaExhausted as exc:
                abort = f"quota exhausted: {exc}"
                v = {"score_A": None, "score_B": None, "winner": "error", "reason": abort[:300]}
            except (RuntimeError, AttributeError, json.JSONDecodeError, subprocess.TimeoutExpired) as exc:
                # A failed call (rate limit, budget, malformed output) is an error, never a tie.
                v = {"score_A": None, "score_B": None, "winner": "error", "reason": f"run failed: {exc}"[:300]}
        skill_score = v["score_A"] if skill_is_a else v["score_B"]
        base_score = v["score_B"] if skill_is_a else v["score_A"]
        winner = {"A": "skill" if skill_is_a else "baseline", "B": "baseline" if skill_is_a else "skill",
                  "error": "error"}.get(v.get("winner"), "tie")
        results.append({"skill": skill, "prompt": ev["prompt"], "winner": winner, "skill_score": skill_score,
                        "baseline_score": base_score, "reason": v.get("reason", "")})
        print(f"{winner:<8} {skill:<36} skill={skill_score} base={base_score}  {ev['prompt'][:60]}")

    if args.merge and args.json and args.json.exists():  # replace re-run tasks, keep the rest
        old = json.loads(args.json.read_text(encoding="utf-8"))["results"]
        rerun = {(r["skill"], r["prompt"]) for r in results}
        results = [r for r in old if (r["skill"], r["prompt"]) not in rerun] + results
    valid = [r for r in results if r["winner"] != "error"]
    errors = len(results) - len(valid)
    wins = sum(r["winner"] == "skill" for r in valid)
    losses = sum(r["winner"] == "baseline" for r in valid)
    numeric = (int, float)
    scored = [r for r in valid if isinstance(r["skill_score"], numeric) and isinstance(r["baseline_score"], numeric)]
    delta = sum(r["skill_score"] - r["baseline_score"] for r in scored) / max(len(scored), 1)
    print(f"\n{len(valid)} graded tasks: skill wins {wins}, baseline wins {losses}, ties {len(valid) - wins - losses}; "
          f"mean score delta {delta:+.2f}" + (f"; {errors} failed runs excluded" if errors else ""))
    validity = run_validity(_CALLS["calls"], _CALLS["errors"], args.max_error_rate)
    print(f"validity: {'VALID' if validity['valid'] else 'INVALID - ' + validity['invalid_reason']}"
          + (f"; {abort}" if abort else ""))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps({"model": args.model, "judge_model": args.judge_model or args.model,
                                         "validity": validity, "abort_reason": abort,
                                         "graded": len(valid), "errors": errors,
                                         "win_rate": wins / max(len(valid), 1), "mean_delta": delta,
                                         "results": results}, indent=2) + "\n", encoding="utf-8")
    return 0 if validity["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
