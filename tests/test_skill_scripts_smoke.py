"""Smoke tests for every script shipped in skills/ (original and adapted), on every CI OS.

1. Every script compiles.
2. Every script with an argparse CLI and standard-library-only top-level imports runs
   `--help` offline. It must exit 0, or exit with a clear "install X" message when an optional
   scientific dependency is missing. A raw Python traceback is a failure.
"""

from __future__ import annotations

import os
import subprocess
import sys

import pytest
from script_inventory import SKILLS, help_testable, scripts

ALL = scripts()
HELP = [p for p in ALL if help_testable(p)]
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")


def _id(p):
    return p.relative_to(SKILLS).as_posix()


@pytest.mark.parametrize("path", ALL, ids=_id)
def test_script_compiles(path):
    compile(path.read_text(encoding="utf-8"), str(path), "exec")


@pytest.mark.parametrize("path", HELP, ids=_id)
def test_script_help_runs_offline(path):
    r = subprocess.run([sys.executable, str(path), "--help"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=60, cwd=path.parent, env=ENV)
    output = r.stdout + r.stderr
    assert "Traceback (most recent call last)" not in output, output[-1500:]
    if r.returncode != 0:
        assert any(w in output.lower() for w in ("install", "required", "not installed")), output[-800:]


def test_inventory_is_meaningful():
    assert len(ALL) > 400 and len(HELP) > 250


def test_flowio_help_runs_without_optional_dependencies():
    path = SKILLS / "flowio" / "scripts" / "inspect_fcs.py"
    assert path in HELP
    isolated_env = {key: value for key, value in ENV.items() if key != "PYTHONPATH"}

    help_result = subprocess.run(
        [sys.executable, "-S", str(path), "--help"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        cwd=path.parent,
        env=isolated_env,
    )
    assert help_result.returncode == 0, help_result.stdout + help_result.stderr
    assert "--stats" in help_result.stdout

    run_result = subprocess.run(
        [sys.executable, "-S", str(path), "missing.fcs"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        cwd=path.parent,
        env=isolated_env,
    )
    assert run_result.returncode == 2
    assert "Install FlowIO" in run_result.stderr
    assert "Traceback" not in run_result.stdout + run_result.stderr


@pytest.mark.parametrize(("script", "args", "option"), [
    ("graph_neural_network.py", ["--dataset", "tox21"], "--epochs"),
    ("predict_solubility.py", [], "--smiles-col"),
    ("transfer_learning.py", ["--model", "grover", "--dataset", "bbbp"], "--model"),
])
def test_deepchem_cli_without_optional_dependencies(script, args, option):
    path = SKILLS / "deepchem" / "scripts" / script
    isolated_env = {key: value for key, value in ENV.items() if key != "PYTHONPATH"}

    def run(*arguments):
        return subprocess.run(
            [sys.executable, "-S", str(path), *arguments],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=60, cwd=path.parent, env=isolated_env,
        )

    help_result = run("--help")
    assert help_result.returncode == 0, help_result.stdout + help_result.stderr
    assert option in help_result.stdout
    assert path in HELP

    result = run(*args)
    assert result.returncode == 2
    assert "pip install deepchem" in result.stderr
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize(("script", "args", "option"), [
    ("profiler_to_waypoint.py", ["--input", "{data}", "--format", "generic", "--output", "{out}"], "--taxonomy-column"),
    ("vocab_coverage.py", ["--data", "{data}"], "--report-missing"),
])
def test_waypoint_bio_cli_without_optional_dependencies(tmp_path, script, args, option):
    path = SKILLS / "waypoint-bio" / "scripts" / script
    data = tmp_path / "sample.tsv"
    data.write_text("sample_id\tk__Bacteria\ns1\t1.0\n", encoding="utf-8")
    out = tmp_path / "out.csv"
    isolated_env = {key: value for key, value in ENV.items() if key != "PYTHONPATH"}

    def run(*arguments):
        return subprocess.run(
            [sys.executable, "-S", str(path), *arguments],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=60, cwd=path.parent, env=isolated_env,
        )

    assert path in HELP
    help_result = run("--help")
    assert help_result.returncode == 0, help_result.stdout + help_result.stderr
    assert option in help_result.stdout

    resolved = [a.format(data=data, out=out) for a in args]
    result = run(*resolved)
    assert result.returncode == 2, result.stdout + result.stderr
    assert "pip install pandas" in result.stderr
    assert "Traceback" not in result.stdout + result.stderr
