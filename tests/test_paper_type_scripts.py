"""Offline tests for the paper-type writing scripts (scientific-writing router and its sibling skills)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SKILLS_DIR / script), *args], capture_output=True, text=True,
                          encoding="utf-8", timeout=120)


def write(tmp: Path, name: str, text: str) -> Path:
    p = tmp / name
    p.write_text(text, encoding="utf-8")
    return p


# ---------------------------------------------------------------- scientific-writing/section_budget.py

DRAFT = """---
title: demo
---
# Abstract
We measured one two three four five.

# 1. Introduction
Alpha beta [@key] gamma [link text](https://example.org).

## Background
Delta epsilon.

Figure 1: A caption with five words.

```python
ignored code words here
```

# References
Ref one two three.
"""


def test_section_budget_counts_and_excludes(tmp_path: Path):
    md = write(tmp_path, "d.md", DRAFT)
    r = run("scientific-writing/scripts/section_budget.py", str(md), "--exclude", "References",
            "--exclude-captions", "--json")
    assert r.returncode == 0, r.stderr
    rep = json.loads(r.stdout)
    secs = {s["heading"]: s for s in rep["sections"]}
    assert secs["Abstract"]["words"] == 8  # heading word included
    assert secs["1. Introduction"]["words"] == 10  # 7 body + 3 heading words (incl. Background); no caption or code
    assert secs["References"]["excluded"] is True
    assert rep["total_words_counted"] == 18
    assert rep["caption_words"] == 7


def test_section_budget_fails_on_limits_and_missing(tmp_path: Path):
    md = write(tmp_path, "d.md", DRAFT)
    r = run("scientific-writing/scripts/section_budget.py", str(md), "--section", "Abstract<=3",
            "--require", "Methods", "--max-total", "10", "--exclude", "References", "--json")
    assert r.returncode == 1
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert codes == {"section-over", "missing-section", "total-over"}


def test_section_budget_limits_file_and_bad_input(tmp_path: Path):
    md = write(tmp_path, "d.md", DRAFT)
    lim = write(tmp_path, "l.json", json.dumps({"total": {"min": 100}, "exclude": ["References"]}))
    r = run("scientific-writing/scripts/section_budget.py", str(md), "--limits", str(lim), "--json")
    assert r.returncode == 1 and json.loads(r.stdout)["findings"][0]["code"] == "total-under"
    assert run("scientific-writing/scripts/section_budget.py", str(md), "--section", "Abstract=3").returncode == 2
    assert run("scientific-writing/scripts/section_budget.py", str(tmp_path / "nope.md")).returncode == 2


def test_scoping_review_is_in_guideline_registry():
    r = run("scientific-writing/scripts/select_reporting_guidelines.py", "select", "--study-design", "scoping_review")
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)["summary"]["primary"] == ["prisma-scr-2018"]
