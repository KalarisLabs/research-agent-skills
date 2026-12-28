"""analyze_results.py must explain a wrong path instead of showing a traceback."""

import subprocess
import sys

from script_inventory import SKILLS

SCRIPT = SKILLS / "diffdock" / "scripts" / "analyze_results.py"


def _run(path):
    return subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True,
                          encoding="utf-8", timeout=60)


def test_a_file_instead_of_a_folder_is_reported(tmp_path):
    result_file = tmp_path / "rank1.sdf"
    result_file.touch()
    result = _run(result_file)
    assert result.returncode == 1
    assert result.stdout == f"Error: Not a directory: {result_file}\n"
    assert result.stderr == ""


def test_the_folder_with_that_file_is_still_read(tmp_path):
    (tmp_path / "rank1_confidence0.87.sdf").touch()
    result = _run(tmp_path)
    assert result.returncode == 0, result.stderr
    assert "0.870 (High" in result.stdout
