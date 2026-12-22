"""Offline tests for skills/arxiv-submission/scripts/arxiv_preflight.py."""

from __future__ import annotations

import json
import subprocess
import sys

from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "arxiv-submission" / "scripts" / "arxiv_preflight.py"
MAIN = (r"\documentclass{article}" "\n" r"\usepackage{graphicx}" "\n" r"\begin{document}" "\n"
        r"\includegraphics{fig1}" "\n" r"\bibliography{refs}" "\n" r"\end{document}" "\n")


def project(tmp_path, files: dict[str, str | bytes]):
    for name, content in files.items():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content if isinstance(content, bytes) else content.encode())
    return tmp_path


def run(path):
    r = subprocess.run([sys.executable, str(SCRIPT), str(path), "--json"], capture_output=True, text=True,
                       encoding="utf-8", timeout=60)
    return r.returncode, (json.loads(r.stdout) if r.stdout.startswith("{") else r.stderr)


def msgs(out, sev=None):
    return " | ".join(f["message"] for f in out["findings"] if sev in (None, f["severity"]))


def test_clean_project_passes(tmp_path):
    project(tmp_path, {"main.tex": MAIN, "main.bbl": "x", "fig1.pdf": b"%PDF"})
    code, out = run(tmp_path)
    assert code == 0, out


def test_bib_without_bbl_is_ok_when_bib_uploaded(tmp_path):
    project(tmp_path, {"main.tex": MAIN, "refs.bib": "@misc{a}", "fig1.pdf": b"%PDF"})
    code, out = run(tmp_path)
    assert code == 0, msgs(out)


def test_missing_bib_and_bbl_is_error(tmp_path):
    project(tmp_path, {"main.tex": MAIN, "fig1.pdf": b"%PDF"})
    code, out = run(tmp_path)
    assert code == 1 and "blocks the submission" in msgs(out, "error")


def test_bbl_name_must_match_main(tmp_path):
    project(tmp_path, {"main.tex": MAIN, "other.bbl": "x", "fig1.pdf": b"%PDF"})
    code, out = run(tmp_path)
    assert code == 1 and "main.bbl" in msgs(out, "error")


def test_case_mismatch_is_error(tmp_path):
    project(tmp_path, {"main.tex": MAIN, "main.bbl": "x", "Fig1.pdf": b"%PDF"})
    code, out = run(tmp_path)
    assert code == 1 and "case mismatch" in msgs(out, "error")


def test_eps_with_pdflatex_is_error(tmp_path):
    project(tmp_path, {"main.tex": MAIN.replace("fig1", "fig1.eps"), "main.bbl": "x", "fig1.eps": b"%!PS"})
    code, out = run(tmp_path)
    assert code == 1 and "no on-the-fly figure conversion" in msgs(out, "error")


def test_private_files_and_comments_flagged(tmp_path):
    project(tmp_path, {"main.tex": MAIN + "% TODO ask reviewer 2\n", "main.bbl": "x", "fig1.pdf": b"%PDF",
                       "response_to_reviewers.tex": "x", ".git/config": "x"})
    code, out = run(tmp_path)
    text = msgs(out, "warning")
    assert "private/working file" in text and "hidden file" in text and "TODO" in text


def test_today_in_date_warns(tmp_path):
    project(tmp_path, {"main.tex": MAIN.replace(r"\begin{document}", r"\date{\today}" "\n" r"\begin{document}"),
                       "main.bbl": "x", "fig1.pdf": b"%PDF"})
    _, out = run(tmp_path)
    assert "\\today" in msgs(out, "warning")


def test_bad_folder_exit_2(tmp_path):
    code, _ = run(tmp_path / "nope")
    assert code == 2
