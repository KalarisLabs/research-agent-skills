#!/usr/bin/env python3
"""Generate the eval corpus served by the skills.kalarislabs.com site.

web/public/evals.json  <- evals/*/evals.json  (compact: skill, prompt, expected, near_miss)

web/public/skills.json is written by tools/build_catalog.py, like the other catalog copies.

Standard library only. Exit codes: 0 ok / --check clean, 1 --check found drift, 2 bad input.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web" / "public"


def build_evals() -> str:
    rows = []
    for f in sorted((ROOT / "evals").glob("*/evals.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        skill = data.get("skill_name", f.parent.name)
        for e in data.get("evals", []):
            rows.append({
                "s": skill,
                "p": e.get("prompt", ""),
                "e": e.get("expected_output", ""),
                "n": e.get("should_trigger") is False,
            })
    return json.dumps({"count": len(rows), "evals": rows}, ensure_ascii=False, separators=(",", ":")) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="fail if generated files are out of date")
    args = ap.parse_args()
    try:
        outputs = {
            WEB / "evals.json": build_evals(),
        }
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    stale = [p for p, text in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    if args.check:
        for p in stale:
            print(f"stale: {p.relative_to(ROOT)}")
        return 1 if stale else 0
    for p in stale:
        p.write_text(outputs[p], encoding="utf-8", newline="\n")
        print(f"wrote {p.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
