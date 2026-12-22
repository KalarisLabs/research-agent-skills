"""Offline tests for skills/reference-manager-interop/scripts/check_roundtrip.py."""

from __future__ import annotations

import json
import subprocess
import sys

from common import SKILLS_DIR

DIR = SKILLS_DIR / "reference-manager-interop" / "scripts"
CONVERT = DIR / "convert_refs.py"
CHECK = DIR / "check_roundtrip.py"

BIB = """@article{a1, author={van der Berg, Jan and Smith, A.}, title={Drought legacy effects}, journal={Nature}, year={2020}, doi={10.1/ab}}
@book{b2, author={Lopez, Maria}, title={Soil carbon}, publisher={Press}, year={2018}}
"""


def run(script, *args):
    r = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True,
                       encoding="utf-8", timeout=60)
    return r.returncode, r.stdout, r.stderr


def test_roundtrip_pass(tmp_path):
    src = tmp_path / "s.bib"
    src.write_text(BIB, encoding="utf-8")
    for ext in ("ris", "json"):
        out = tmp_path / f"o.{ext}"
        assert run(CONVERT, src, out)[0] == 0
        code, stdout, _ = run(CHECK, src, out, "--json")
        assert code == 0, stdout
        assert json.loads(stdout)["status"] == "PASS"


def test_lost_entry_fails(tmp_path):
    src = tmp_path / "s.bib"
    src.write_text(BIB, encoding="utf-8")
    out = tmp_path / "o.bib"
    out.write_text(BIB.split("\n")[0] + "\n", encoding="utf-8")
    code, stdout, _ = run(CHECK, src, out, "--json")
    kinds = {f["kind"] for f in json.loads(stdout)["findings"]}
    assert code == 1 and {"count", "missing"} <= kinds


def test_changed_year_and_author_fail(tmp_path):
    src = tmp_path / "s.bib"
    src.write_text(BIB, encoding="utf-8")
    out = tmp_path / "o.bib"
    out.write_text(BIB.replace("2020", "2021").replace("van der Berg", "Berg"), encoding="utf-8")
    code, stdout, _ = run(CHECK, src, out, "--json")
    kinds = {f["kind"] for f in json.loads(stdout)["findings"]}
    assert code == 1 and {"year", "author"} <= kinds


def test_duplicate_key_fails(tmp_path):
    src = tmp_path / "s.bib"
    src.write_text(BIB, encoding="utf-8")
    out = tmp_path / "o.bib"
    out.write_text(BIB.replace("b2", "a1"), encoding="utf-8")
    code, stdout, _ = run(CHECK, src, out, "--json")
    assert code == 1 and "duplicate-key" in {f["kind"] for f in json.loads(stdout)["findings"]}


def test_usage_errors_exit_2(tmp_path):
    code, _, err = run(CHECK, tmp_path / "missing.bib", tmp_path / "x.bib")
    assert code == 2 and "error" in err
    bad = tmp_path / "x.xyz"
    bad.write_text("x")
    assert run(CHECK, bad, bad)[0] == 2
