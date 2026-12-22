"""Offline tests for reporting-guidelines-checker/checklist_map.py."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "reporting-guidelines-checker" / "scripts" / "checklist_map.py"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8", timeout=60
    )


def checklist(n: int) -> str:
    return "\n".join(
        f"{i}a. placeholder item\n{i}b. placeholder sub" if i % 2 else f"{i}. placeholder item" for i in range(1, n + 1)
    )


def test_init_counts(tmp_path: Path):
    ok = tmp_path / "c30.txt"
    ok.write_text(checklist(30), encoding="utf-8")
    assert (
        run("init", "--guideline", "consort2025", "--checklist", str(ok), "--out", str(tmp_path / "m.csv")).returncode
        == 0
    )
    bad = tmp_path / "c20.txt"
    bad.write_text(checklist(20), encoding="utf-8")
    r = run("init", "--guideline", "consort2025", "--checklist", str(bad), "--out", str(tmp_path / "m2.csv"))
    assert r.returncode == 1 and "expected top-level items" in r.stdout
    empty = tmp_path / "e.txt"
    empty.write_text("no ids here", encoding="utf-8")
    assert (
        run("init", "--guideline", "care", "--checklist", str(empty), "--out", str(tmp_path / "m3.csv")).returncode == 2
    )


def test_check_catches_fabricated_quote(tmp_path: Path):
    ms = tmp_path / "paper.md"
    ms.write_text("We randomised 100 patients using a computer sequence.\n", encoding="utf-8")
    m = tmp_path / "m.csv"
    with m.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["item", "status", "location", "quote"])
        for i in range(1, 14):
            if i == 1:
                w.writerow([i, "reported", "Methods", "randomised 100 patients"])
            elif i == 2:
                w.writerow([i, "reported", "Methods", "sealed opaque envelopes"])  # not in manuscript
            elif i == 3:
                w.writerow([i, "not_applicable", "", ""])  # no reason
            else:
                w.writerow([i, "not_reported", "", ""])
    r = run("check", "--guideline", "care", str(m), "--manuscript", str(ms), "--json")
    assert r.returncode == 1
    probs = {p["item"]: p["problem"] for p in json.loads(r.stdout)["problems"]}
    assert "quote not found" in probs["2"] and "reason" in probs["3"] and "1" not in probs


def test_check_clean_pass(tmp_path: Path):
    ms = tmp_path / "paper.md"
    ms.write_text("Alpha beta.\n", encoding="utf-8")
    m = tmp_path / "m.csv"
    m.write_text(
        "item,status,location,quote\n" + "\n".join(f"{i},not_reported,," for i in range(1, 14)) + "\n", encoding="utf-8"
    )
    assert run("check", "--guideline", "care", str(m), "--manuscript", str(ms)).returncode == 0
    assert run("check", "--guideline", "care", str(tmp_path / "missing.csv")).returncode == 2


def test_check_flags_duplicate_and_blank_item_ids(tmp_path: Path):
    m = tmp_path / "m.csv"
    rows = [f"{i},not_reported,," for i in range(1, 14)] + ["3,not_reported,,", ",not_reported,,"]
    m.write_text("item,status,location,quote\n" + "\n".join(rows) + "\n", encoding="utf-8")
    r = run("check", "--guideline", "care", str(m), "--json")
    probs = [(p["item"], p["problem"]) for p in json.loads(r.stdout)["problems"]]
    assert r.returncode == 1
    assert any(i == "3" and "duplicate" in p for i, p in probs) and any("no item ID" in p for _, p in probs)
