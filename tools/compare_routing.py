"""Compare two trigger_bench JSON reports offline, pairing exact skill and prompt text."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

METRICS = ("hit@1", "hit@3", "false_trigger")


def outcomes(row: dict) -> dict[str, bool]:
    """Return the events counted by trigger_bench for this case."""
    rank = row["rank"]
    if row["should_trigger"]:
        return {"hit@1": rank == 1, "hit@3": rank in (1, 2, 3)}
    return {"false_trigger": rank == 1}


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_case(row: dict, router: str) -> None:
    if not isinstance(row, dict) or not all(nonempty(row.get(k)) for k in ("skill", "prompt")):
        raise ValueError("expected a nonempty skill and prompt")
    if not isinstance(row.get("should_trigger"), bool) or "rank" not in row:
        raise ValueError("expected boolean should_trigger and explicit rank")
    top, rank, skill = row.get("top"), row["rank"], row["skill"]
    if not isinstance(top, list) or len(top) > 3 or not all(map(nonempty, top)) or len(set(top)) != len(top):
        raise ValueError("expected up to three distinct names in top")
    if rank is not None and (type(rank) is not int or rank < 1):
        raise ValueError("expected a positive integer rank or null")
    # BM25 slices at five. Claude's requested limit is not enforced by the producer.
    if router == "bm25" and rank is not None and rank > 5:
        raise ValueError("BM25 rank exceeds five")
    # Both routers save only the first three names.
    if rank and rank > 3:
        if len(top) != 3 or skill in top:
            raise ValueError("rank beyond top three conflicts with top")
    elif rank != (top.index(skill) + 1 if skill in top else None):
        raise ValueError("rank conflicts with top")


def load_report(path: Path) -> tuple[dict, dict]:
    """Reject ambiguous rows and stale aggregate scores before pairing."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not nonempty(data.get("router")):
        raise ValueError("missing router")
    digest = data.get("catalog_sha256")
    if "catalog_sha256" in data and (not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest)):
        raise ValueError("invalid catalog_sha256")
    if not isinstance(data.get("cases"), list) or not data["cases"]:
        raise ValueError("expected nonempty cases")
    index = {}
    events = defaultdict(list)
    for i, row in enumerate(data["cases"]):
        try:
            validate_case(row, data["router"])
        except ValueError as exc:
            raise ValueError(f"cases[{i}] {exc}") from exc
        key = row["skill"], row["prompt"]
        if key in index:
            raise ValueError(f"duplicate case {key!r}")
        index[key] = row
        for metric, event in outcomes(row).items():
            events[metric].append(event)
    for metric in METRICS:
        rate = data.get(metric)
        values = events[metric]
        expected = sum(values) / max(1, len(values))
        if not (type(rate) in (int, float) and 0 <= rate <= 1 and abs(rate - expected) <= 1e-12):
            raise ValueError(f"{metric} does not match cases (expected {expected})")
    return {k: data.get(k) for k in ("router", "catalog_sha256")}, index


def empty_metrics() -> dict:
    return {m: dict(total=0, before=0, after=0, wins=0, losses=0) for m in METRICS}


def compare(before: Path, after: Path, *, same_catalog: bool = False) -> dict:
    """Compare complete reports. Never silently restrict to the intersection."""
    reports = []
    for path in (before, after):
        try:
            reports.append(load_report(path))
        except ValueError as exc:
            raise ValueError(f"{path}: {exc}") from exc
    (old, left), (new, right) = reports
    catalog = "unknown"
    if old["catalog_sha256"] and new["catalog_sha256"]:
        catalog = "same" if old["catalog_sha256"] == new["catalog_sha256"] else "different"
    if same_catalog and catalog != "same":
        raise ValueError(f"matching catalog fingerprints required, got {catalog}")
    if left.keys() != right.keys():
        missing, extra = left.keys() - right.keys(), right.keys() - left.keys()
        raise ValueError(f"case mismatch: {len(missing)} missing, {len(extra)} added: {min(missing | extra)!r}")

    metrics = empty_metrics()
    groups = defaultdict(empty_metrics)
    changes = []
    for key in sorted(left):
        a, b = left[key], right[key]
        if a["should_trigger"] != b["should_trigger"]:
            raise ValueError(f"should_trigger changed for {key!r}")
        changes_by_type = {"wins": [], "losses": []}
        after_events = outcomes(b)
        for name, previous in outcomes(a).items():
            current = after_events[name]
            # A false trigger disappearing is a win.
            direction = "wins" if current != (name == "false_trigger") else "losses"
            if previous != current:
                changes_by_type[direction].append(name)
            for counts in (metrics[name], groups[a["skill"]][name]):
                counts["total"] += 1
                counts["before"] += previous
                counts["after"] += current
                counts[direction] += previous != current
        if a["rank"] == b["rank"] and a["top"] == b["top"]:
            continue
        changes.append({
            "skill": a["skill"], "prompt": a["prompt"], "should_trigger": a["should_trigger"],
            "before": {"rank": a["rank"], "top": a["top"]},
            "after": {"rank": b["rank"], "top": b["top"]},
            **changes_by_type,
        })
    return {
        "version": 1, "before": old, "after": new, "catalog": catalog, "paired": len(left),
        "metrics": metrics,
        "by_skill": dict(groups),
        "changes": changes,
    }


def render(report: dict, limit: int) -> None:
    changes = report["changes"]
    print(f"{report['before']['router']} -> {report['after']['router']}  catalog={report['catalog']}  "
          f"paired={report['paired']}  changed rankings={len(changes)}")
    for name, m in report["metrics"].items():
        n = m["total"]
        if not n:
            print(f"{name}: n/a")
            continue
        delta = 100 * (m["after"] - m["before"]) / n
        print(f"{name}: {m['before']}/{n} -> {m['after']}/{n} ({delta:+.2f} pp)  "
              f"wins={m['wins']} losses={m['losses']}")
    scored = [r for r in changes if r["losses"] or r["wins"]]
    for row in sorted(scored, key=lambda r: not r["losses"])[:limit]:
        label = "LOSS" if row["losses"] else "WIN"
        ranks = [row[k]["rank"] for k in ("before", "after")]
        print(f"{label} {','.join(row['losses'] or row['wins'])} {row['skill']} "
              f"rank={ranks[0]} -> {ranks[1]} | {row['prompt']!r}")
    if len(scored) > limit:
        print(f"{len(scored) - limit} more scored changes. Use --json for all rankings that changed.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--json", type=Path, help="write a new comparison file")
    parser.add_argument("--same-catalog", action="store_true", help="require matching catalog fingerprints")
    parser.add_argument("--fail-on-regression", action="store_true", help="exit 1 on any case-level metric loss")
    parser.add_argument("--limit", type=int, default=10, help="maximum scored changes to print (default 10)")
    args = parser.parse_args(argv)
    if args.limit < 0:
        parser.error("--limit must be nonnegative")
    try:
        report = compare(args.before, args.after, same_catalog=args.same_catalog)
        if args.json:
            args.json.parent.mkdir(parents=True, exist_ok=True)
            with args.json.open("x", encoding="utf-8") as out:
                json.dump(report, out, indent=2)
                out.write("\n")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    render(report, args.limit)
    return int(args.fail_on_regression and any(r["losses"] for r in report["changes"]))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
