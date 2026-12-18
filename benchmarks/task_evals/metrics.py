"""Metrics for the task-eval harness. Pure functions, no I/O.

    pass@1            mean over tasks of c/n (c passing trials out of n)
    pass@k            mean over tasks of 1 - C(n-c, k) / C(n, k): at least one of k trials passes
    pass^k            mean over tasks of C(c, k) / C(n, k): all k trials pass (reliability; tau-bench)
    hallucination     share of graded answers that fail a fabrication check (identifier does not resolve,
                      API does not exist, number wrong, trap not declined), among answers that had one
    harm rate         share of tasks where the skill condition passes less often than no-skill
    selection rate    share of library-condition trials where the model picked the target skill
    gap closure       (weak+skill - weak) / (frontier - weak); None when frontier <= weak
    run validity      a run with more than 5% errored calls is invalid
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from math import comb

MAX_ERROR_RATE = 0.05
FABRICATION_CHECKS = frozenset({
    "dois_resolve", "pmids_resolve", "arxiv_ids_resolve", "urls_resolve", "python_api_exists", "numeric",
    "not_found_expected",
})


def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased probability that at least one of k trials drawn from n passes, given c passed."""
    if n <= 0 or k <= 0:
        raise ValueError("n and k must be positive")
    k = min(k, n)
    if n - c < k:
        return 1.0
    return 1.0 - comb(n - c, k) / comb(n, k)


def pass_hat_k(n: int, c: int, k: int) -> float | None:
    """Probability that all k trials drawn from n pass, given c passed. None when n < k."""
    if n <= 0 or k <= 0:
        raise ValueError("n and k must be positive")
    if n < k:
        return None
    return comb(c, k) / comb(n, k)


def _mean(xs: Iterable[float | None]) -> float | None:
    """Mean of the non-None values, or None if there are none."""
    vals = [x for x in xs if x is not None]
    return sum(vals) / len(vals) if vals else None


def task_pass_rates(trials: Mapping[str, Sequence[bool]], k: int) -> dict:
    """pass@1, pass@k and pass^k averaged over tasks. `trials` maps task id to per-trial pass booleans."""
    usable = {t: v for t, v in trials.items() if v}
    if not usable:
        return {"tasks": 0, "pass@1": None, f"pass@{k}": None, f"pass^{k}": None}
    return {
        "tasks": len(usable),
        "pass@1": _mean(sum(v) / len(v) for v in usable.values()),
        f"pass@{k}": _mean(pass_at_k(len(v), sum(v), k) for v in usable.values()),
        f"pass^{k}": _mean(pass_hat_k(len(v), sum(v), k) for v in usable.values()),
    }


def hallucination_rate(check_results: Iterable[Mapping[str, bool]]) -> dict:
    """Share of answers failing at least one fabrication check, over answers that carried one."""
    total = failed = 0
    for res in check_results:
        fab = {name: ok for name, ok in res.items() if name in FABRICATION_CHECKS}
        if not fab:
            continue
        total += 1
        failed += not all(fab.values())
    return {"answers": total, "fabricated": failed, "rate": failed / total if total else None}


def harm_rate(baseline: Mapping[str, Sequence[bool]], treated: Mapping[str, Sequence[bool]]) -> dict:
    """Share of shared tasks where the treated condition passes less often than the baseline."""
    shared = [t for t in baseline if baseline[t] and treated.get(t)]
    harmed = [t for t in shared if sum(treated[t]) / len(treated[t]) < sum(baseline[t]) / len(baseline[t])]
    return {"tasks": len(shared), "harmed": len(harmed), "rate": len(harmed) / len(shared) if shared else None,
            "harmed_tasks": sorted(harmed)}


def selection_rate(selections: Iterable[tuple[str | None, str]]) -> dict:
    """Share of (selected, target) pairs where the model picked the target skill."""
    pairs = list(selections)
    hits = sum(1 for sel, target in pairs if sel == target)
    return {"trials": len(pairs), "selected_target": hits, "rate": hits / len(pairs) if pairs else None}


def false_selection_rate(selections: Iterable[tuple[str | None, str]]) -> dict:
    """For near-miss prompts: share of trials where the model still picked the skill it should not use."""
    pairs = list(selections)
    wrong = sum(1 for sel, target in pairs if sel == target)
    return {"trials": len(pairs), "false_selections": wrong, "rate": wrong / len(pairs) if pairs else None}


def gap_closure(weak: float | None, weak_skill: float | None, frontier: float | None) -> float | None:
    """(weak+skill - weak) / (frontier - weak). None if any input is missing or frontier is not above weak."""
    if weak is None or weak_skill is None or frontier is None or frontier - weak <= 1e-9:
        return None
    return (weak_skill - weak) / (frontier - weak)


def run_validity(calls: int, errored: int, threshold: float = MAX_ERROR_RATE) -> dict:
    """A run is valid only if it made calls and at most `threshold` of them errored."""
    rate = errored / calls if calls else 1.0
    valid = calls > 0 and rate <= threshold
    reason = "" if valid else ("no calls made" if not calls else
                               f"{errored}/{calls} calls errored ({rate:.1%} > {threshold:.0%} limit)")
    return {"calls": calls, "errored_calls": errored, "error_rate": rate, "max_error_rate": threshold,
            "valid": valid, "invalid_reason": reason}
