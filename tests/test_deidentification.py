"""Offline tests for deidentification-anonymization scripts (regex engine; no Presidio needed)."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

SCRIPTS = SKILLS_DIR / "deidentification-anonymization" / "scripts"


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True,
                          encoding="utf-8", timeout=120)


TEXT = ("Interviewer: Hi Maria Lopez, call me on 415-555-0199 or mail jane.doe@example.org.\n"
        "Maria: I was born on 03/04/1980 and live in Fresno.\n")


def test_redact_text_regex(tmp_path: Path):
    src = tmp_path / "p01.txt"
    src.write_text(TEXT, encoding="utf-8")
    names = tmp_path / "roster.txt"
    names.write_text("Maria Lopez\n", encoding="utf-8")
    out = tmp_path / "out"
    log = tmp_path / "log.csv"
    r = run("redact_text.py", str(src), "--engine", "regex", "--names", str(names), "--split-names",
            "--out-dir", str(out), "--log", str(log), "--check-residual", "--json")
    assert r.returncode == 0, r.stdout + r.stderr
    data = json.loads(r.stdout)
    assert data["engine"] == "regex" and data["redactions"] >= 4 and data["residual_hits"] in ([], 0)
    redacted = (out / "p01.txt").read_text(encoding="utf-8")
    for leaked in ("Maria", "Lopez", "555-0199", "jane.doe@example.org", "03/04/1980"):
        assert leaked not in redacted
    rows = list(csv.DictReader(log.open(encoding="utf-8")))
    assert rows and "Maria" not in log.read_text(encoding="utf-8")


def test_redact_text_missing_input_exit2(tmp_path: Path):
    assert run("redact_text.py", str(tmp_path / "nope.txt")).returncode == 2


def write_table(path: Path, rows: list[tuple]) -> None:
    path.write_text("age_band,sex,dx\n" + "\n".join(",".join(r) for r in rows) + "\n", encoding="utf-8")


def test_kanon_pass_and_fail(tmp_path: Path):
    ok = tmp_path / "ok.csv"
    write_table(ok, [("30-39", "F", "a"), ("30-39", "F", "b"), ("40-49", "M", "a"), ("40-49", "M", "b")])
    assert run("kanon_check.py", str(ok), "--qi", "age_band,sex", "--sensitive", "dx", "--k", "2", "--l", "2",
               "--json").returncode == 0
    bad = tmp_path / "bad.csv"
    write_table(bad, [("30-39", "F", "a"), ("30-39", "F", "a"), ("40-49", "M", "a")])
    r = run("kanon_check.py", str(bad), "--qi", "age_band,sex", "--k", "2", "--json")
    assert r.returncode == 1
    assert run("kanon_check.py", str(bad), "--qi", "nonexistent", "--k", "2").returncode == 2
