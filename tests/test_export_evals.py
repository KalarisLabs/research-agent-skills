from __future__ import annotations

import io
import json
import subprocess
import sys

import export_evals


def test_export_matches_every_source_prompt(tmp_path, monkeypatch):
    output = tmp_path / "dist" / "evals.jsonl"
    monkeypatch.setattr(export_evals, "OUTPUT", output)
    assert export_evals.main([]) == 0

    root = export_evals.ROOT
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True, timeout=20).strip()
    rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
    by_id = {(row["skill"], row["id"]): row for row in rows}
    assert len(by_id) == len(rows)
    for path in (root / "evals").glob("*/evals.json"):
        suite = json.loads(path.read_text(encoding="utf-8"))
        provenance = suite.get("provenance", "")
        for ev in suite["evals"]:
            assert by_id.pop((suite["skill_name"], ev["id"])) == {
                "skill": suite["skill_name"],
                "id": ev["id"],
                "prompt": ev["prompt"],
                "expected_output": ev.get("expected_output", ""),
                "files": ev.get("files", []),
                "provenance": provenance,
                "reviewed": bool(provenance.strip()) and "pending review" not in provenance.lower(),
                "commit": commit,
            }
    assert not by_id


def test_export_order_defaults_and_provenance(tmp_path, monkeypatch):
    output = tmp_path / "evals.jsonl"
    monkeypatch.setattr(export_evals, "EVALS", tmp_path)
    monkeypatch.setattr(export_evals, "OUTPUT", output)
    provenance = "merged from one: PeNdInG ReViEw; two: reviewed"
    suites = [
        {"skill_name": "gamma", "provenance": "  ", "evals": [{"id": 1, "prompt": "Blank provenance"}]},
        {"skill_name": "beta", "evals": [{"id": 1, "prompt": "No provenance"}]},
        {
            "skill_name": "alpha",
            "provenance": provenance,
            "evals": [
                {"id": "b", "prompt": "Follow up", "follow_up": True},
                {"id": 10, "prompt": "Near miss", "should_trigger": False},
                {"id": "a", "prompt": "Trap", "trap": True},
                {"id": 2, "prompt": "Compare α\nand β", "files": ["files/α.txt", "files/β.txt"]},
            ],
        },
    ]
    for suite in suites:
        folder = tmp_path / suite["skill_name"]
        folder.mkdir()
        (folder / "evals.json").write_text(json.dumps(suite), encoding="utf-8")

    assert export_evals.main([]) == 0
    first = output.read_bytes()
    assert export_evals.main([]) == 0
    assert output.read_bytes() == first
    assert first.endswith(b"\n") and b"\r" not in first
    rows = [json.loads(line) for line in first.decode("utf-8").splitlines()]
    assert [(r["skill"], r["id"]) for r in rows] == [
        ("alpha", 2), ("alpha", 10), ("alpha", "a"), ("alpha", "b"), ("beta", 1), ("gamma", 1)
    ]
    assert rows[0]["prompt"] == "Compare α\nand β"
    assert rows[0]["files"] == ["files/α.txt", "files/β.txt"]
    assert all(r["provenance"] == provenance and r["reviewed"] is False for r in rows[:4])
    assert rows[-2]["provenance"] == "" and rows[-2]["reviewed"] is False
    assert rows[-1]["provenance"] == "  " and rows[-1]["reviewed"] is False
    assert rows[-1]["expected_output"] == "" and rows[-1]["files"] == []


def test_export_prints_unicode_path_on_legacy_console(tmp_path, monkeypatch):
    output = tmp_path / "α" / "evals.jsonl"
    stdout = io.TextIOWrapper(io.BytesIO(), encoding="cp1252", write_through=True)
    monkeypatch.setattr(sys, "stdout", stdout)
    monkeypatch.setattr(export_evals, "OUTPUT", output)

    assert export_evals.main([]) == 0
    assert str(output) in stdout.buffer.getvalue().decode("utf-8")


def test_invalid_suite_does_not_replace_export(tmp_path, monkeypatch, capsys):
    output = tmp_path / "evals.jsonl"
    monkeypatch.setattr(export_evals, "EVALS", tmp_path)
    monkeypatch.setattr(export_evals, "OUTPUT", output)
    output.write_text("previous\n", encoding="utf-8")
    (tmp_path / "broken").mkdir()
    (tmp_path / "broken" / "evals.json").write_text("{", encoding="utf-8")

    assert export_evals.main([]) == 2
    assert "evals.json" in capsys.readouterr().err
    assert output.read_text(encoding="utf-8") == "previous\n"
