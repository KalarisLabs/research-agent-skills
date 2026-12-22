"""Offline tests for skills/abstract-and-title/scripts/check_abstract.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "abstract-and-title" / "scripts" / "check_abstract.py"
SOURCE = ("Cluster-randomized trial in 36 senior centers; 612 adults aged 65+. Mean difference -2.1 "
          "(95% CI -3.4 to -0.8) on the UCLA Loneliness Scale at 12 weeks. Depression did not differ.")


def run(tmp_path: Path, draft: str, *args: str, source: str | None = SOURCE) -> tuple[int, dict]:
    d = tmp_path / "draft.txt"
    d.write_text(draft, encoding="utf-8")
    cmd = [sys.executable, str(SCRIPT), str(d), "--json", *args]
    if source is not None:
        s = tmp_path / "source.txt"
        s.write_text(source, encoding="utf-8")
        cmd += ["--source", str(s)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=60)
    return r.returncode, (json.loads(r.stdout) if r.stdout.strip() else {})


def codes(rep: dict) -> set[str]:
    return {f["code"] for f in rep["findings"]}


def test_clean_structured_abstract_passes(tmp_path):
    draft = ("Background: Loneliness is common in older adults.\n"
             "Methods: A cluster-randomized trial in 36 senior centers enrolled 612 adults.\n"
             "Results: Loneliness fell more with walking groups (mean difference \u22122.1, 95% CI \u22123.4 to \u22120.8). "
             "Depression did not differ.\n"
             "Conclusions: Peer-led walking groups may reduce loneliness.")
    code, rep = run(tmp_path, draft, "--max-words", "250", "--headings", "Background,Methods,Results,Conclusions")
    assert code == 0, rep
    assert "untraceable-number" not in codes(rep)


def test_invented_number_hype_and_chatter_fail(tmp_path):
    draft = "**Abstract**\nWalking groups gave a groundbreaking 40% drop in loneliness in 612 adults."
    code, rep = run(tmp_path, draft)
    assert code == 1
    assert {"untraceable-number", "chatter", "hype"} <= codes(rep)


def test_significance_without_test_in_source(tmp_path):
    code, rep = run(tmp_path, "Scores fell significantly in 36 centers.", source="Scores fell in 36 centers.")
    assert code == 1 and "unsupported-significance" in codes(rep)


def test_word_limit_and_heading_order(tmp_path):
    draft = "Results: 612 adults.\nBackground: older adults " + "word " * 30
    code, rep = run(tmp_path, draft, "--max-words", "20", "--headings", "Background,Results")
    assert code == 1
    assert {"over-word-limit", "heading-order"} <= codes(rep)


def test_highlights_line_limits(tmp_path):
    draft = "- Sensor detects lead down to 5 ppb\n- " + "x" * 90 + "\n"
    code, rep = run(tmp_path, draft, "--lines", "3-5", "--max-line-chars", "85", source="5 ppb")
    assert code == 1
    assert {"line-count", "line-too-long"} <= codes(rep)


def test_title_word_limit_and_req_file(tmp_path):
    req = tmp_path / "req.yaml"
    req.write_text("per_line_max_words: 5\n", encoding="utf-8")
    code, rep = run(tmp_path, "Short title here\nA title that is clearly far too long for this", "--req", str(req),
                    source=None)
    assert code == 1 and "line-too-many-words" in codes(rep)


def test_thousands_separator_matches(tmp_path):
    code, rep = run(tmp_path, "We studied 14212 admissions.", source="14,212 ICU admissions")
    assert code == 0, rep


def test_bad_input_exits_2(tmp_path):
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / "missing.txt")], capture_output=True, text=True,
                       timeout=60)
    assert r.returncode == 2
