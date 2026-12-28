"""What skills/gtars/scripts/bed_validator.py finds in small BED files."""

import json
import subprocess
import sys

from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "gtars" / "scripts" / "bed_validator.py"


def run(tmp_path, text, *args):
    (tmp_path / "in.bed").write_text(text, encoding="utf-8", newline="\n")
    result = subprocess.run([sys.executable, str(SCRIPT), "--input", "in.bed", "--assembly", "hg38", *args],
                            capture_output=True, text=True, encoding="utf-8", timeout=60, cwd=tmp_path)
    return result.returncode, json.loads(result.stdout)


def test_valid_file_passes(tmp_path):
    code, report = run(tmp_path, "chr1\t0\t10\nchr1\t20\t30\n")
    assert code == 0
    assert report["ok"] is True
    assert report["errors"] == {}
    assert report["input"]["records"] == 2


def test_end_before_start_fails(tmp_path):
    code, report = run(tmp_path, "chr1\t10\t5\n")
    assert code == 2
    assert report["ok"] is False
    assert report["errors"] == {"end_before_start": 1}


def test_unsorted_rows_pass_unless_sorting_is_required(tmp_path):
    rows = "chr1\t20\t30\nchr1\t0\t10\n"

    code, report = run(tmp_path, rows)
    assert code == 0
    assert report["input"]["out_of_order_records"] == 1

    code, report = run(tmp_path, rows, "--require-sorted")
    assert code == 2
    assert report["errors"] == {"sorting_required": 1}


def test_empty_file_fails_unless_allowed(tmp_path):
    code, report = run(tmp_path, "")
    assert code == 2
    assert report["errors"] == {"no_data_records": 1}

    code, report = run(tmp_path, "", "--allow-empty")
    assert code == 0
    assert report["ok"] is True
