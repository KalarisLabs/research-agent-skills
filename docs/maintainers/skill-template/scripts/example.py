"""Count words per `##` section of a Markdown draft and compare them with word limits.

Template script for docs/maintainers/skill-standard.md: standard library only, argparse, `--json` output,
exit 0 = pass, 1 = check failed, 2 = usage or input error.

Usage:
    python scripts/example.py draft.md --limits limits.json
    python scripts/example.py draft.md --limits limits.json --json report.json

limits.json maps a section heading to its word limit, e.g. {"Abstract": 250}. Fenced code blocks and
HTML comments are not counted.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):  # Windows consoles default to cp1252
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

WORD = re.compile(r"[\w'’-]+", re.UNICODE)


def sections(text: str) -> dict[str, int]:
    """Return {heading: word count} for every `## ` section; text before the first heading is ignored."""
    text = re.sub(r"```.*?```|~~~.*?~~~|<!--.*?-->", "", text, flags=re.S)
    counts: dict[str, int] = {}
    current = None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*#*\s*$", line)
        if m:
            current = m.group(1).strip()
            counts.setdefault(current, 0)
        elif current is not None:
            counts[current] += len(WORD.findall(line))
    return counts


def compare(counts: dict[str, int], limits: dict[str, int]) -> list[dict]:
    """One row per section or limit: words, limit and status (verified | over | missing | not-applicable)."""
    rows = []
    for name in list(counts) + [k for k in limits if k not in counts]:
        words, limit = counts.get(name), limits.get(name)
        if words is None:
            status = "missing"
        elif limit is None:
            status = "not-applicable"
        else:
            status = "verified" if words <= limit else "over"
        rows.append({"section": name, "words": words, "limit": limit, "status": status})
    return rows


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft", type=Path, help="Markdown draft with ## section headings")
    ap.add_argument("--limits", type=Path, required=True, help="JSON object: section heading -> word limit")
    ap.add_argument("--json", type=Path, help="write the report as JSON to this path")
    args = ap.parse_args(argv)
    try:
        text = args.draft.read_text(encoding="utf-8")
        limits = json.loads(args.limits.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not isinstance(limits, dict) or not all(isinstance(v, int) and v > 0 for v in limits.values()):
        print("error: limits must be a JSON object of positive integers", file=sys.stderr)
        return 2
    counts = sections(text)
    if not counts:
        print("error: no '## ' section headings found in the draft", file=sys.stderr)
        return 2
    rows = compare(counts, limits)
    for r in rows:
        print(f"{r['status']:<15} {r['section']:<30} {r['words']!s:>6} / {r['limit']!s}")
    if args.json:
        args.json.write_text(json.dumps({"rows": rows}, indent=2) + "\n", encoding="utf-8")
    return 1 if any(r["status"] in ("over", "missing") for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
