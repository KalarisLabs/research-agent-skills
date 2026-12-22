"""Offline tests for qualitative-coding scripts."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

S = SKILLS_DIR / "qualitative-coding" / "scripts"


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(S / script), *args], capture_output=True, text=True, encoding="utf-8", timeout=60
    )


TRANSCRIPT = """[00:00:01] Interviewer: How did the clinic visits feel?
[00:00:09] P01: Honestly I felt invisible to the system, nobody called me back for weeks.
[00:00:20] Interviewer: Tell me more.
[00:00:25] P01: My daughter helped me with the app, but it kept logging me out.
"""


def make(tmp_path: Path, rows: str) -> tuple[Path, Path]:
    t = tmp_path / "tr"
    t.mkdir()
    (t / "p01.txt").write_text(TRANSCRIPT, encoding="utf-8")
    c = tmp_path / "codings.csv"
    c.write_text("code,file,quote,speaker\n" + rows, encoding="utf-8")
    return c, t


def test_verify_quotes(tmp_path: Path):
    rows = (
        'Alienation,p01.txt,"I felt invisible to the system",P01\n'
        'Tech,p01.txt,"it kept logging me out",P01\n'
        'Alienation,p01.txt,"I felt invisible to the whole system",P01\n'
        'Tech,p01.txt,"the app never worked at all for me",P01\n'
        'Tech,p01.txt,"How did the clinic visits feel",P01\n'
        'Other,p01.txt,"My daughter helped [...] logging me out",P01\n'
    )
    c, t = make(tmp_path, rows)
    book = tmp_path / "cb.csv"
    book.write_text("code,definition\nAlienation,x\nTech,y\n", encoding="utf-8")
    r = run("verify_quotes.py", str(c), "--transcripts", str(t), "--codebook", str(book), "--json")
    assert r.returncode == 1
    res = json.loads(r.stdout)
    kinds = {(p["row"], p["problem"]) for p in res["problems"]}
    assert (4, "quote_not_verbatim") in kinds and (5, "quote_not_found") in kinds
    assert (6, "speaker_mismatch") in kinds and (7, "code_not_in_codebook") in kinds
    assert res["verified"] == 2 and not any(p["row"] in (2, 3) for p in res["problems"])


def test_verify_all_good_and_errors(tmp_path: Path):
    c, t = make(tmp_path, 'Tech,p01.txt,"it kept logging me out",P01\n')
    assert run("verify_quotes.py", str(c), "--transcripts", str(t)).returncode == 0
    assert run("verify_quotes.py", str(c), "--transcripts", str(tmp_path / "nope")).returncode == 2


def codes_csv(tmp_path: Path, pairs: list[tuple[str, str]]) -> Path:
    lines = ["unit,coder,code"]
    for i, (a, b) in enumerate(pairs):
        lines += [f"u{i},A,{a}", f"u{i},B,{b}"]
    p = tmp_path / "codes.csv"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


def test_intercoder_known_values(tmp_path: Path):
    pairs = [("a", "a")] * 4 + [("b", "b")] * 4 + [("a", "b"), ("b", "a")]
    r = run("intercoder.py", str(codes_csv(tmp_path, pairs)), "--json", "--min-alpha", "0.5")
    res = json.loads(r.stdout)
    assert r.returncode == 0
    assert res["kappa"] == 0.6 and res["percent_agreement"] == 0.8 and abs(res["alpha_nominal"] - 0.62) < 0.01
    r = run("intercoder.py", str(codes_csv(tmp_path, pairs)), "--min-alpha", "0.8")
    assert r.returncode == 1


def test_intercoder_missing_and_bad_input(tmp_path: Path):
    p = tmp_path / "c.csv"
    p.write_text("unit,coder,code\nu1,A,x\nu2,A,y\n", encoding="utf-8")
    assert run("intercoder.py", str(p)).returncode == 2
    p.write_text("unit,coder,code\nu1,A,x\nu1,A,y\nu1,B,x\n", encoding="utf-8")
    assert run("intercoder.py", str(p)).returncode == 2


def test_quote_spanning_two_speakers_fails_speaker_check(tmp_path: Path):
    tdir = tmp_path / "tr"
    tdir.mkdir()
    (tdir / "p01.txt").write_text(
        "[00:00:01] P01: I felt invisible to the system overall.\n[00:00:09] Interviewer: Tell me more about the app.\n",
        encoding="utf-8",
    )
    codings = tmp_path / "c.csv"
    quote = "invisible to the system overall. Tell me more about"
    codings.write_text(f'code,file,quote,speaker\nA,p01.txt,"{quote}",P01\n', encoding="utf-8")
    r = run("verify_quotes.py", str(codings), "--transcripts", str(tdir), "--json")
    assert r.returncode == 1
    problem = json.loads(r.stdout)["problems"][0]
    assert problem["problem"] == "speaker_mismatch" and "Interviewer" in problem["actual"]
    # The same quote inside one turn still verifies.
    codings.write_text('code,file,quote,speaker\nA,p01.txt,"felt invisible to the system",P01\n', encoding="utf-8")
    assert run("verify_quotes.py", str(codings), "--transcripts", str(tdir)).returncode == 0
