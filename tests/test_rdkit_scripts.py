"""The rdkit scripts must show their options without RDKit, and say how to install it when they need it."""

import os
import subprocess
import sys

import pytest
from script_inventory import SKILLS, help_testable

SCRIPTS = sorted((SKILLS / "rdkit" / "scripts").glob("[!_]*.py"))
ARGS = {"similarity_search": ["CCO", "library.smi"]}


def _run(tmp_path, script, *args):
    # This module hides an RDKit that is installed here.
    (tmp_path / "rdkit.py").write_text("raise ImportError(\"No module named 'rdkit'\")\n", encoding="utf-8")
    env = {**os.environ, "PYTHONPATH": str(tmp_path), "PYTHONIOENCODING": "utf-8"}
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, encoding="utf-8",
                          timeout=60, cwd=tmp_path, env=env)


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.stem)
def test_help_works_without_rdkit(tmp_path, script):
    assert help_testable(script)
    result = _run(tmp_path, script, "--help")
    assert result.returncode == 0, result.stderr
    assert "--output" in result.stdout


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.stem)
def test_a_real_run_without_rdkit_says_how_to_install_it(tmp_path, script):
    result = _run(tmp_path, script, *ARGS.get(script.stem, ["CCO"]))
    assert result.returncode == 1
    assert "uv pip install rdkit" in result.stdout
    assert "Traceback" not in result.stderr
