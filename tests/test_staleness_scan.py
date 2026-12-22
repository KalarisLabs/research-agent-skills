"""Tests for tools/staleness_scan.py."""

from __future__ import annotations

import datetime as dt
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("staleness_scan", ROOT / "tools" / "staleness_scan.py")
mod = importlib.util.module_from_spec(spec)
sys.modules["staleness_scan"] = mod
spec.loader.exec_module(mod)

TODAY = dt.date(2026, 12, 18)


def kinds(text: str, rel: str = "skills/x/SKILL.md") -> list[tuple[str, str]]:
    return [(f["kind"], f["token"]) for f in mod.scan_text(text, rel, TODAY)]


def test_retired_model():
    assert ("retired-model", "claude-3-opus-20240229") in kinds('model="claude-3-opus-20240229"')


def test_gpt4_does_not_match_gpt4o():
    assert ("retired-model", "gpt-4") not in kinds("use gpt-4o for this")


def test_future_shutdown_is_deprecated_not_retired():
    assert ("deprecated-model", "claude-opus-4-5") in kinds("claude-opus-4-5")


def test_short_id_needs_model_context():
    assert kinds("GO:o3 and O(1) cost") == []
    assert ("retired-model", "o3") in kinds('model="o3"')


def test_python_pin_and_min():
    assert ("eol-python-pin", "3.9") in kinds("conda create python=3.9")
    assert ("eol-python-min", "3.8") in kinds("Requires Python 3.8+")
    assert kinds("python=3.12") == []


def test_past_upcoming_only_in_prose():
    text = "The deadline will be 2025-01-15 for submissions."
    assert ("past-upcoming", "2025-01-15") in kinds(text)
    assert kinds("```\n" + text + "\n```") == []
    assert kinds(text, "skills/x/run.py") == []


def test_review_stamp_not_flagged():
    assert kinds("Deadline rules as of 2025-01-15 are strict.") == []


def test_main_runs_on_one_skill(tmp_path, capsys):
    skill = tmp_path / "s"
    skill.mkdir()
    (skill / "SKILL.md").write_text("Use gpt-3.5-turbo\n", encoding="utf-8")
    assert mod.main([str(skill), "--today", "2026-12-18"]) == 0
    assert '"findings": 1' in capsys.readouterr().out
