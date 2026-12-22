"""Offline tests for interview-transcription-diarization scripts (no whisperx or audio needed)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

S = SKILLS_DIR / "interview-transcription-diarization" / "scripts"


def run(script: str, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    e = {**os.environ, **(env or {})}
    e.pop("HF_TOKEN", None) if env is None else None
    return subprocess.run(
        [sys.executable, str(S / script), *args], capture_output=True, text=True, encoding="utf-8", timeout=60, env=e
    )


def seg(a, b, sp, text, score=0.9):
    s = {"start": a, "end": b, "text": text, "words": [{"word": w, "score": score} for w in text.split()]}
    if sp:
        s["speaker"] = sp
    return s


GOOD = {
    "segments": [
        seg(0, 5, "SPEAKER_00", "Tell me about your day."),
        seg(6, 20, "SPEAKER_01", "It was long but fine overall."),
        seg(21, 25, "SPEAKER_00", "Thank you."),
    ]
}


def test_qc_pass_and_render(tmp_path: Path):
    f = tmp_path / "a.json"
    f.write_text(json.dumps(GOOD), encoding="utf-8")
    roles = tmp_path / "roles.json"
    roles.write_text(json.dumps({"SPEAKER_00": "Interviewer", "SPEAKER_01": "P01"}), encoding="utf-8")
    txt = tmp_path / "a.txt"
    r = run(
        "transcript_qc.py",
        str(f),
        "--expected-speakers",
        "2",
        "--duration",
        "30",
        "--roles",
        str(roles),
        "--txt",
        str(txt),
        "--json",
    )
    assert r.returncode == 0, r.stdout
    out = txt.read_text(encoding="utf-8")
    assert "Interviewer: Tell me" in out and "P01: It was long" in out


def test_qc_detects_problems(tmp_path: Path):
    bad = {
        "segments": [
            seg(0, 5, "SPEAKER_00", "hello"),
            seg(5, 10, None, "no speaker"),
            seg(10, 15, "SPEAKER_01", "x"),
            seg(15, 20, "SPEAKER_02", "thank you thank you thank you thank you thank you"),
        ]
    }
    f = tmp_path / "b.json"
    f.write_text(json.dumps(bad), encoding="utf-8")
    r = run("transcript_qc.py", str(f), "--expected-speakers", "2", "--json")
    assert r.returncode == 1
    codes = {i["code"] for i in json.loads(r.stdout)["issues"]}
    assert {"unlabelled", "speaker_count", "repetition_loop"} <= codes
    assert run("transcript_qc.py", str(tmp_path / "none.json")).returncode == 2


def test_transcribe_dry_run_and_prereqs(tmp_path: Path):
    a = tmp_path / "a.wav"
    a.write_bytes(b"RIFF")
    r = run("transcribe.py", str(a), "--diarize", "--dry-run")
    assert r.returncode == 2 and "HF_TOKEN" in r.stderr
    r = run(
        "transcribe.py",
        str(a),
        "--language",
        "en",
        "--diarize",
        "--min-speakers",
        "2",
        "--dry-run",
        env={"HF_TOKEN": "secret123"},
    )
    assert r.returncode == 0 and "secret123" not in r.stdout and "--min_speakers 2" in r.stdout
    nonaudio = run("transcribe.py", str(tmp_path / "x.txt"))
    assert nonaudio.returncode == 2
    # The token stays in the environment unless the caller opts in to argv.
    assert "--hf_token" not in r.stdout
    opted_in = run("transcribe.py", str(a), "--diarize", "--token-in-argv", "--dry-run", env={"HF_TOKEN": "secret123"})
    assert opted_in.returncode == 0 and "--hf_token ***" in opted_in.stdout and "secret123" not in opted_in.stdout
