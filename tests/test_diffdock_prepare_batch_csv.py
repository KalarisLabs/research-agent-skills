"""Exercise prepare_batch_csv.py without pandas or RDKit."""

import subprocess
import sys

import pytest
from script_inventory import SKILLS

SCRIPT = SKILLS / "diffdock" / "scripts" / "prepare_batch_csv.py"


def _run(*args):
    return subprocess.run([sys.executable, "-E", "-S", str(SCRIPT), *args], capture_output=True, text=True,
                          encoding="utf-8", timeout=60)


def test_help_without_pandas_or_rdkit():
    result = _run("--help")
    assert result.returncode == 0, result.stderr
    assert "--create" in result.stdout
    assert "--validate" in result.stdout
    assert "Warning:" not in result.stdout
    assert result.stderr == ""


@pytest.mark.parametrize("action", ["--create", "--validate"])
def test_missing_pandas_reports_install_command(tmp_path, action):
    path = tmp_path / "batch.csv"
    if action == "--create":
        result = _run(action, "--output", str(path))
    else:
        path.touch()
        result = _run(str(path), action)
    assert result.returncode == 1, result.stderr
    assert "uv pip install pandas" in result.stderr
    assert "Traceback" not in result.stderr
