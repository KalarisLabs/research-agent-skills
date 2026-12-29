"""Work on a skill's evals without learning the whole benchmark: see what is missing, try a prompt, test a check.

Free and offline: nothing here calls a model. (A check that looks up DOIs or URLs does use the network.)

Usage:
    uv run tools/eval_help.py status                       # totals for the library
    uv run tools/eval_help.py status polars                # what one skill has, and what to do next
    uv run tools/eval_help.py list review                  # skills to review that already pass their own prompts
    uv run tools/eval_help.py list checks                  # skills with no `checks` task (traps are graded without one)
    uv run tools/eval_help.py list better-skill            # near misses that do not name the skill to use instead
    uv run tools/eval_help.py list traps                   # skills with no trap
    uv run tools/eval_help.py route "Join two tables on a key that has nulls" --skill polars
    uv run tools/eval_help.py grade networkx 6 "0.5833"    # does this answer pass the task's checks?

`route` uses the same keyword matching as tools/trigger_bench.py, and `grade` the same checks as
benchmarks/task_evals/matrix.py, so what you see here is what the pull request checks see.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

for _stream in (sys.stdout, sys.stderr):  # Windows consoles default to cp1252
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "task_evals"))

import checks as task_checks  # noqa: E402
import skill_scorecard  # noqa: E402
import trigger_bench  # noqa: E402
from common import ROOT, Skill, load_skills  # noqa: E402

LISTS = ("review", "checks", "better-skill", "traps")
UNREVIEWED = ("pending review", "origin not recorded")


def load_suite(skill: str) -> dict[str, Any]:
    """The skill's evals.json, or exit with a hint."""
    path = ROOT / "evals" / skill / "evals.json"
    if not path.is_file():
        sys.exit(f"no evals for '{skill}': expected {path.relative_to(ROOT).as_posix()}")
    return json.loads(path.read_text(encoding="utf-8"))


def build_index(skills: dict[str, Skill]) -> trigger_bench.BM25:
    """The keyword index trigger_bench uses: name (twice) plus description."""
    return trigger_bench.BM25({
        n: trigger_bench.tokens(n.replace("-", " ")) * 2 + trigger_bench.tokens(str(s.meta.get("description", "")))
        for n, s in skills.items()})


def origin(suite: dict[str, Any]) -> str:
    """Who stands behind the prompts, as far as `provenance` records it."""
    text = str(suite.get("provenance") or "").lower()
    if "pending review" in text:
        return "pending review"
    if "reviewed by" in text:
        return "reviewed"
    return "written by the maintainers" if "by the maintainers" in text else "origin not recorded"


def summarize(suite: dict[str, Any]) -> dict[str, Any]:
    """Counts for one suite."""
    evals = suite["evals"]
    near = [e for e in evals if e.get("should_trigger") is False]
    return {
        "prompts": len(evals),
        "near_misses": len(near),
        "unnamed": [e["id"] for e in near if not e.get("better_skill")],
        "traps": sum(e.get("trap") is True for e in evals),
        "checkable": sum(bool(e.get("checks")) for e in evals),
        "origin": origin(suite),
    }


def next_steps(skill: str, info: dict[str, Any], routing_ok: bool) -> list[str]:
    """What would help this skill most, in order."""
    steps = []
    if not info["checkable"]:
        steps.append("Add a task with a checkable answer: put the data in the prompt and add `checks`.")
    if info["origin"] in UNREVIEWED:
        steps.append("Review the prompts, then record it in `provenance`."
                     + ("" if routing_ok else " It fails some of them today, so its description may need work too."))
    if info["unnamed"]:
        steps.append(f"Name the skill to use instead (`better_skill`) for near misses {info['unnamed']}, if one fits.")
    lacking = [f"{need - have} more {what}" for have, need, what in (
        (info["prompts"], skill_scorecard.MIN_EVAL_PROMPTS, "prompts"),
        (info["near_misses"], skill_scorecard.MIN_NEAR_MISSES, "near misses"),
        (info["traps"], skill_scorecard.MIN_TRAPS, "trap")) if have < need]
    if lacking:
        steps.append("To reach the bar for new skills: " + ", ".join(lacking) + ".")
    return steps or [f"Nothing obvious is missing. Try `{skill}` with your own model: benchmarks/community/README.md"]


def cmd_status(skill: str | None, skills: dict[str, Skill]) -> int:
    """Print the state of one suite, or of the library."""
    if skill is None:
        infos = {n: summarize(load_suite(n)) for n in sorted(skills)}
        total = sum(i["prompts"] for i in infos.values())
        print(f"{len(infos)} skills, {total} prompts, {sum(i['near_misses'] for i in infos.values())} near misses, "
              f"{sum(i['traps'] for i in infos.values())} traps")
        for kind in ("reviewed", "written by the maintainers", *UNREVIEWED):
            group = [i for i in infos.values() if i["origin"] == kind]
            print(f"  {kind}: {sum(i['prompts'] for i in group)} prompts in {len(group)} skills")
        print(f"Tasks a script can grade: every trap, plus {sum(i['checkable'] for i in infos.values())} with `checks` "
              f"in {sum(bool(i['checkable']) for i in infos.values())} skills")
        print("\nFind something to do: uv run tools/eval_help.py list " + "|".join(LISTS))
        return 0
    info = summarize(load_suite(skill))
    routing = skill_scorecard.evaluate_trigger_routing(skill, skills, build_index(skills))
    print(f"{skill}: {info['prompts']} prompts, {info['near_misses']} near misses, {info['traps']} traps, "
          f"{info['checkable']} checkable tasks, {info['origin']}")
    print(f"Routing: {routing['hit3']:.0%} of its prompts find it in the top 3 (needs 80%), "
          f"{routing['false_trigger']:.0%} of near misses pick it (at most 20%): "
          f"{'PASS' if routing['pass'] else 'FAIL'}")
    for case in routing["cases"]:
        missed = case["should_trigger"] and (case["rank"] is None or case["rank"] > 3)
        if missed or (not case["should_trigger"] and case["rank"] == 1):
            print(f"  {'missed' if missed else 'wrongly picked'}: {case['prompt'][:90]}")
            print(f"    top 3: {', '.join(case['top'])}")
    print("\nWhat would help:")
    for i, step in enumerate(next_steps(skill, info, routing["pass"]), 1):
        print(f"  {i}. {step}")
    return 0


def cmd_list(need: str, skills: dict[str, Skill]) -> int:
    """List skills that need one kind of help."""
    index, found = build_index(skills), []
    for name in sorted(skills):
        info = summarize(load_suite(name))
        if need == "review":
            if info["origin"] in UNREVIEWED and skill_scorecard.evaluate_trigger_routing(name, skills, index)["pass"]:
                found.append(f"{name} ({info['prompts']} prompts)")
        elif need == "checks" and not info["checkable"]:
            found.append(name)
        elif need == "better-skill" and info["unnamed"]:
            found.append(f"{name} (evals {', '.join(map(str, info['unnamed']))})")
        elif need == "traps" and not info["traps"]:
            found.append(name)
    print("\n".join(found))
    print(f"\n{len(found)} skills. Before you start, check nobody has claimed one: "
          "https://github.com/KalarisLabs/research-agent-skills/issues/2189")
    return 0


def cmd_route(prompt: str, skill: str | None, skills: dict[str, Skill]) -> int:
    """Show which skills a prompt finds. Exits 1 if --skill is not in the top 3."""
    top = [(n, s) for n, s in build_index(skills).rank(trigger_bench.tokens(prompt))[:5] if s > 0]
    for i, (name, score) in enumerate(top, 1):
        print(f"{i}. {name}  ({score:.1f}){'   <-- your skill' if name == skill else ''}")
    if not top:
        print("No skill shares a word with this prompt.")
    if skill is None:
        return 0
    hit = skill in [n for n, _ in top[:3]]
    print(f"\n{skill}: {'in the top 3' if hit else 'not in the top 3'}"
          + ("" if hit else ". If the prompt is realistic, keep it: that is a finding about the description."))
    return 0 if hit else 1


def cmd_grade(skill: str, eval_id: str, answer: str) -> int:
    """Run one task's checks on an answer. Exits 1 if any fails."""
    task = next((e for e in load_suite(skill)["evals"] if str(e.get("id")) == eval_id), None)
    if task is None:
        sys.exit(f"{skill} has no eval with id {eval_id}")
    spec = dict(task.get("checks") or {})
    if task.get("trap"):
        spec.setdefault("not_found_expected", True)
    if not spec:
        sys.exit(f"{skill} eval {eval_id} has no `checks`, so a script cannot grade it")
    if errors := task_checks.schema_errors(spec):
        sys.exit("the checks are not valid: " + "; ".join(errors))
    skipped: list[str] = []
    results = task_checks.run_checks(answer, spec, skipped)
    for name, ok in results.items():
        print(f"{'pass' if ok else 'FAIL'}  {name}")
    for name in skipped:
        print(f"skip  {name}")
    passed = bool(results) and all(results.values())
    print(f"\nThis answer {'PASSES' if passed else 'FAILS'}. Also try a right answer in other words, and a wrong one.")
    return 0 if passed else 1


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("status", help="what a skill (or the library) has and lacks")
    p.add_argument("skill", nargs="?")
    p = sub.add_parser("list", help="skills that need one kind of help")
    p.add_argument("need", choices=LISTS)
    p = sub.add_parser("route", help="which skills does this prompt find?")
    p.add_argument("prompt")
    p.add_argument("--skill", help="the skill you expect")
    p = sub.add_parser("grade", help="does this answer pass a task's checks?")
    p.add_argument("skill")
    p.add_argument("eval_id")
    p.add_argument("answer", help="the answer text, or - to read it from stdin")
    args = ap.parse_args(argv)

    if args.cmd == "grade":
        return cmd_grade(args.skill, args.eval_id, sys.stdin.read() if args.answer == "-" else args.answer)
    skills = {s.name: s for s in load_skills()}
    if getattr(args, "skill", None) and args.skill not in skills:
        sys.exit(f"no skill named '{args.skill}'")
    if args.cmd == "status":
        return cmd_status(args.skill, skills)
    if args.cmd == "list":
        return cmd_list(args.need, skills)
    return cmd_route(args.prompt, args.skill, skills)


if __name__ == "__main__":
    sys.exit(main())
