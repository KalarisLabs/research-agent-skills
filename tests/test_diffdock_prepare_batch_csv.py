"""Exercise prepare_batch_csv.py without pandas or RDKit."""

import subprocess
import sys

import pytest
from script_inventory import SKILLS

SCRIPT = SKILLS / "diffdock" / "scripts" / "prepare_batch_csv.py"


def _run_python(*args):
    return subprocess.run([sys.executable, "-E", "-S", *args], cwd=SCRIPT.parent, capture_output=True,
                          text=True, encoding="utf-8", timeout=60, check=False)


@pytest.mark.parametrize(("args", "returncode"), [(["--help"], 0), ([], 1)])
def test_help_without_pandas_or_rdkit(args, returncode):
    result = _run_python(SCRIPT, *args)
    assert result.returncode == returncode, result.stderr
    assert "--create" in result.stdout
    assert "--validate" in result.stdout
    assert "Warning:" not in result.stdout
    assert result.stderr == ""


@pytest.mark.parametrize("action", ["--create", "--validate"])
def test_missing_pandas_reports_install_command(tmp_path, action):
    path = tmp_path / "batch.csv"
    if action == "--create":
        result = _run_python(SCRIPT, action, "--output", str(path))
    else:
        path.touch()
        result = _run_python(SCRIPT, str(path), action)
    assert result.returncode == 1, result.stderr
    assert "uv pip install pandas" in result.stderr
    assert "Traceback" not in result.stderr


def test_missing_rdkit_warns_once():
    result = _run_python("-c", """
from prepare_batch_csv import validate_smiles
for smiles in ("CCO", "CC"):
    assert validate_smiles(smiles) == (True, "RDKit not available for validation")
""")
    assert result.returncode == 0, result.stderr
    assert result.stdout.count("Warning: RDKit not available") == 1
