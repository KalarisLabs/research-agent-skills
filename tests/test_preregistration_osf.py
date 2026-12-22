"""Offline tests for preregistration-osf scripts."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

S = SKILLS_DIR / "preregistration-osf" / "scripts"


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(S / script), *args], capture_output=True, text=True, encoding="utf-8", timeout=60
    )


RAW = {
    "registration": {
        "id": "abcde",
        "attributes": {
            "title": "T",
            "date_registered": "2026-01-10T00:00:00Z",
            "registration_responses": {"1-1": "N = 200", "1-2": "Exclude failed attention checks", "1-3": ["a.csv"]},
        },
    },
    "blocks": [
        {"index": 0, "block_type": "question-label", "schema_block_group_key": "g1", "display_text": "Sample size"},
        {
            "index": 1,
            "block_type": "long-text-input",
            "schema_block_group_key": "g1",
            "registration_response_key": "1-1",
        },
        {"index": 2, "block_type": "question-label", "schema_block_group_key": "g2", "display_text": "Exclusions"},
        {
            "index": 3,
            "block_type": "long-text-input",
            "schema_block_group_key": "g2",
            "registration_response_key": "1-2",
        },
    ],
    "schema_name": "OSF Preregistration",
}


def test_fetch_offline_and_diff(tmp_path: Path):
    raw = tmp_path / "raw.json"
    raw.write_text(json.dumps(RAW), encoding="utf-8")
    reg = tmp_path / "registered.json"
    assert run("osf_fetch.py", "--from-file", str(raw), "--out", str(reg)).returncode == 0
    fields = json.loads(reg.read_text(encoding="utf-8"))["fields"]
    assert fields["Sample size"] == "N = 200" and fields["Exclusions"].startswith("Exclude")
    final = tmp_path / "final.md"
    final.write_text(
        "## Sample size\nN = 187\n\n## Exclusions\nExclude failed attention checks\n\n## Extra test\nt-test\n",
        encoding="utf-8",
    )
    r = run("prereg_diff.py", str(reg), str(final), "--data-start", "2026-03-01", "--json")
    assert r.returncode == 1
    out = json.loads(r.stdout)
    assert (
        out["counts"] == {"unchanged": 1, "changed": 1, "only_registered": 1, "only_final": 1}
        or out["counts"]["changed"] == 1
    )
    assert out["timeline"].startswith("ok")
    changed = next(x for x in out["rows"] if x["field"] == "Sample size")
    assert "200" in changed["numbers_registered_only"] and "187" in changed["numbers_final_only"]


def test_timeline_violation_and_identical(tmp_path: Path):
    a = tmp_path / "a.md"
    a.write_text("## Plan\nsame text\n", encoding="utf-8")
    b = tmp_path / "b.md"
    b.write_text("## Plan\nsame text\n", encoding="utf-8")
    assert run("prereg_diff.py", str(a), str(b)).returncode == 0
    r = run("prereg_diff.py", str(a), str(b), "--registered-date", "2026-05-01", "--data-start", "2026-03-01", "--json")
    assert r.returncode == 1 and "VIOLATION" in r.stdout


def test_bad_input():
    assert run("osf_fetch.py", "not-an-id!").returncode == 2
    assert run("prereg_diff.py", "nope.md", "nope2.md").returncode == 2
