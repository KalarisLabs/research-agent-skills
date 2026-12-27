#!/usr/bin/env python3
"""Entry point of the "Check references" GitHub Action. Standard library only.

Reads its settings from INPUT_FILES, INPUT_FAIL_ON and INPUT_BADGE_FILE, checks each entry with the
citation-verification skill, then writes annotations, a job summary, step outputs and optional badge data.
Exit codes: 0 passed, 1 failing references found, 2 bad settings or no references.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "citation-verification" / "scripts"))
from verify_citations import GOOD, check_entry, parse_bib  # noqa: E402

PROBLEMS = ("mismatch", "doi-not-found", "not-found", "id-not-found", "retracted")
FAIL_ON = {"problems": PROBLEMS, "retracted": ("retracted",), "never": ()}
PAGE = "https://github.com/KalarisLabs/research-agent-skills/tree/main/actions/check-references"
DELAY = 0.2


def find_files(root: Path, patterns: str) -> list[Path]:
    """Return the files matching the patterns, ignoring anything that resolves outside the repository."""
    found = set()
    for pattern in filter(None, (p.strip() for p in patterns.splitlines())):
        if pattern.startswith("/") or ".." in Path(pattern).parts:
            raise ValueError(f"pattern must stay inside the repository: {pattern}")
        found.update(p for p in root.glob(pattern) if p.is_file() and p.resolve().is_relative_to(root.resolve()))
    return sorted(found)


def check_file(path: Path) -> list[dict]:
    """Check every entry in one .bib file. A failed lookup is reported as `error`, never as verified."""
    text = path.read_text(encoding="utf-8", errors="replace")
    report = []
    seen: dict[str, int] = {}  # where the search for a repeated key continues
    for entry in parse_bib(text):
        try:
            result = check_entry(entry)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, SyntaxError) as exc:
            result = {"key": entry.get("_key"), "status": "error", "problems": [f"lookup failed: {exc}"]}
        if result["status"] in GOOD and any("retraction check skipped" in p for p in result.get("problems") or []):
            result["status"] = "uncertain"  # the paper exists, but nobody checked whether it was retracted
        key = re.escape(str(result.get("key") or ""))
        at = re.compile(r"@\w+\s*[{(]\s*" + key + r"\s*,").search(text, seen.get(key, 0)) if key else None
        start = at.start() if at else 0
        seen[key] = at.end() if at else 0
        report.append({**result, "file": path, "line": text.count("\n", 0, start) + 1})
        time.sleep(DELAY)
    return report


def command_text(text: str, is_property: bool = False) -> str:
    """Escape text for a workflow command, so that .bib content cannot start a command of its own."""
    text = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    return text.replace(":", "%3A").replace(",", "%2C") if is_property else text


def cell(text: str) -> str:
    """Escape text for a Markdown table cell."""
    text = re.sub(r"\s+", " ", text).replace("&", "&amp;").replace("<", "&lt;")
    return re.sub(r"([\\`*_\[\]|@])", r"\\\1", text)


def badge(report: list[dict], today: str) -> dict:
    """Return shields.io endpoint data. It always states the count and the date, never a bare "verified"."""
    good = sum(r["status"] in GOOD for r in report)
    problems = sum(r["status"] in PROBLEMS for r in report)
    color = "red" if problems else "brightgreen" if good == len(report) else "yellow"
    return {"schemaVersion": 1, "label": "references checked", "message": f"{good}/{len(report)} on {today}",
            "color": color}


def summary(report: list[dict], root: Path, today: str) -> str:
    """Return the job summary in Markdown."""
    good = sum(r["status"] in GOOD for r in report)
    lines = ["## Reference check", "", f"{good} of {len(report)} references matched a record on {today}.", ""]
    rest = [r for r in report if r["status"] not in GOOD]
    if rest:
        lines += ["| Reference | File | Result | Why |", "|---|---|---|---|"]
        for r in rest:
            where = f"{cell(r['file'].relative_to(root).as_posix())}:{r['line']}"
            why = cell("; ".join(r.get("problems") or []))
            lines.append(f"| {cell(str(r.get('key')))} | {where} | {r['status']} | {why} |")
        lines += ["", "`uncertain`, `unverifiable` and `error` mean the check could not decide. Look at these by hand."]
    lines += ["", "A match shows that a work exists and agrees with your entry. It does not show that the work "
              f"supports your claim. [About this check]({PAGE})", ""]
    return "\n".join(lines)


def main() -> int:
    """Run the action."""
    root = Path(os.environ.get("GITHUB_WORKSPACE") or ".").resolve()
    fail_on = os.environ.get("INPUT_FAIL_ON") or "problems"
    badge_file = os.environ.get("INPUT_BADGE_FILE", "").strip()
    try:
        if fail_on not in FAIL_ON:
            raise ValueError(f"fail-on must be one of {', '.join(FAIL_ON)}, not {fail_on}")
        target = (root / badge_file).resolve()
        if badge_file and not target.is_relative_to(root):
            raise ValueError("badge-file must stay inside the repository")
        files = find_files(root, os.environ.get("INPUT_FILES") or "**/*.bib")
        report = [r for path in files for r in check_file(path)]
        if not report:
            raise ValueError("no references found; check the files setting")
    except (ValueError, OSError, IndexError) as exc:
        print(f"::error::{command_text(str(exc))}")
        return 2

    today = datetime.now(UTC).date().isoformat()
    for r in report:
        if r["status"] in GOOD:
            continue
        level = "error" if r["status"] in FAIL_ON[fail_on] else "warning"
        name = command_text(r["file"].relative_to(root).as_posix(), is_property=True)
        why = "; ".join(r.get("problems") or [r["status"]])
        message = command_text(f"{r.get('key')}: {r['status']}. {why}")
        print(f"::{level} file={name},line={r['line']}::{message}")
    good = sum(r["status"] in GOOD for r in report)
    problems = sum(r["status"] in PROBLEMS for r in report)
    undecided = len(report) - good - problems
    print(f"{len(report)} checked, {good} verified, {problems} with problems, {undecided} undecided")

    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(summary(report, root, today))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.write(f"checked={len(report)}\nverified={good}\nproblems={problems}\n")
    if badge_file:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(badge(report, today)) + "\n", encoding="utf-8")
    return 1 if any(r["status"] in FAIL_ON[fail_on] for r in report) else 0


if __name__ == "__main__":
    sys.exit(main())
