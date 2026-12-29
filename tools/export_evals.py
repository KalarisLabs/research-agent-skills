#!/usr/bin/env python3
"""Export every evals/<skill>/evals.json prompt to dist/evals/evals.jsonl."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALS = ROOT / "evals"
OUTPUT = ROOT / "dist" / "evals" / "evals.jsonl"


def build_rows(commit: str) -> list[dict]:
    rows = []
    for path in sorted(EVALS.glob("*/evals.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            skill = data["skill_name"]
            if skill != path.parent.name:
                raise ValueError("skill_name must match the directory name")
            if not isinstance(data["evals"], list):
                raise ValueError("evals must be a list")
            provenance = data.get("provenance", "")
            if not isinstance(provenance, str):
                raise ValueError("provenance must be a string")
            reviewed = bool(provenance.strip()) and "pending review" not in provenance.lower()
            for ev in data["evals"]:
                if type(ev["id"]) not in (int, str):
                    raise ValueError("id must be an integer or string")
                if not isinstance(ev["prompt"], str) or not ev["prompt"].strip():
                    raise ValueError(f"eval {ev['id']}: expected a non-empty prompt")
                rows.append({
                    "skill": skill,
                    "id": ev["id"],
                    "prompt": ev["prompt"],
                    "expected_output": ev.get("expected_output", ""),
                    "files": ev.get("files", []),
                    "provenance": provenance,
                    "reviewed": reviewed,
                    "commit": commit,
                })
        except KeyError as exc:
            raise ValueError(f"{path}: missing field {exc}") from exc
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{path}: {exc}") from exc
    if not rows:
        raise ValueError(f"no prompts found in {EVALS}/*/evals.json")
    return sorted(rows, key=lambda row: (row["skill"], isinstance(row["id"], str), row["id"]))


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    argparse.ArgumentParser(description=__doc__).parse_args(argv)
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True, timeout=20
        ).stdout.strip()
        rows = build_rows(commit)
        text = "".join(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n" for row in rows)
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(text, encoding="utf-8", newline="\n")
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {len(rows)} prompts to {OUTPUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
