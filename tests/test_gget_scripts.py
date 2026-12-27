"""The gget scripts must show their options without gget, and say how to install it when they need it."""

import os
import subprocess
import sys

import pytest
from script_inventory import SKILLS, help_testable

SCRIPTS = sorted((SKILLS / "gget" / "scripts").glob("*.py"))


def _run(tmp_path, script, *args):
    # This module hides a gget that is installed here.
    (tmp_path / "gget.py").write_text("raise ImportError(\"No module named 'gget'\")\n", encoding="utf-8")
    env = {**os.environ, "PYTHONPATH": str(tmp_path), "PYTHONIOENCODING": "utf-8"}
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, encoding="utf-8",
                          timeout=60, cwd=tmp_path, env=env)


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.stem)
def test_help_works_without_gget(tmp_path, script):
    assert help_testable(script)
    result = _run(tmp_path, script, "--help")
    assert result.returncode == 0, result.stderr
    assert "--output" in result.stdout


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.stem)
def test_a_real_run_without_gget_says_how_to_install_it(tmp_path, script):
    result = _run(tmp_path, script, "BRCA1")
    assert result.returncode == 1
    assert "uv pip install gget" in result.stderr
    assert "Traceback" not in result.stderr
