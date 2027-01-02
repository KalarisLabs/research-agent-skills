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


@pytest.mark.parametrize(("script", "args"), [
    ("profiler_to_waypoint.py", ["--input", "{data}", "--format", "generic", "--output", "{out}"]),
    ("vocab_coverage.py", ["--data", "{data}"]),
])
def test_waypoint_bio_preserves_unrelated_module_not_found_traceback(tmp_path, script, args):
    path = SKILLS / "waypoint-bio" / "scripts" / script
    data = tmp_path / "sample.tsv"
    data.write_text("sample_id\tk__Bacteria\ns1\t1.0\n", encoding="utf-8")
    out = tmp_path / "out.csv"

    broken_pandas = tmp_path / "pandas"
    broken_pandas.mkdir()
    broken_init = broken_pandas / "__init__.py"
    broken_init.write_text(
        "raise ModuleNotFoundError(\"No module named 'pandas._missing_internal'\", "
        "name='pandas._missing_internal')\n",
        encoding="utf-8",
    )
    env = dict(ENV, PYTHONPATH=str(tmp_path))

    resolved = [a.format(data=data, out=out) for a in args]
    result = subprocess.run(
        [sys.executable, "-S", str(path), *resolved],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=60, cwd=path.parent, env=env,
    )
    assert result.returncode not in (0, 2), result.stdout + result.stderr
    assert "Traceback (most recent call last)" in result.stderr
    assert "pandas._missing_internal" in result.stderr
    assert str(broken_init) in result.stderr


def test_waypoint_bio_parquet_missing_engine_and_csv_roundtrip(tmp_path):
    import importlib.util

    if importlib.util.find_spec("pandas") is None:
        pytest.skip("pandas is not installed in this environment")

    profiler = SKILLS / "waypoint-bio" / "scripts" / "profiler_to_waypoint.py"
    vocab = SKILLS / "waypoint-bio" / "scripts" / "vocab_coverage.py"

    sample_tsv = tmp_path / "sample.tsv"
    sample_tsv.write_text("sample_id\tk__Bacteria\ns1\t1.0\n", encoding="utf-8")
    out_csv = tmp_path / "out.csv"

    def run(script_path, *arguments):
        return subprocess.run(
            [sys.executable, str(script_path), *arguments],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=60, cwd=script_path.parent, env=ENV,
        )

    # Normal CSV conversion succeeds when pandas is installed.
    csv_result = run(profiler, "--input", str(sample_tsv), "--format", "generic", "--output", str(out_csv))
    assert csv_result.returncode == 0, csv_result.stdout + csv_result.stderr
    assert out_csv.exists()
    csv_text = out_csv.read_text(encoding="utf-8")
    assert "Taxa" in csv_text and "Relative Abundances" in csv_text

    # Normal CSV loading in vocab_coverage succeeds when pandas is installed.
    load_check = subprocess.run(
        [
            sys.executable, "-c",
            "import sys; from pathlib import Path; "
            f"sys.path.insert(0, {str(vocab.parent)!r}); "
            "import vocab_coverage; "
            f"df = vocab_coverage.load_dataframe(Path({str(out_csv)!r})); "
            "assert {'Taxa', 'Relative Abundances'}.issubset(df.columns) "
            "and df['Taxa'].iloc[0] == ['k__Bacteria'] "
            "and df['Relative Abundances'].iloc[0] == [1.0]",
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=60, env=ENV,
    )
    assert load_check.returncode == 0, load_check.stdout + load_check.stderr

    has_parquet_engine = (
        importlib.util.find_spec("pyarrow") is not None
        or importlib.util.find_spec("fastparquet") is not None
    )
    out_parquet = tmp_path / "out.parquet"
    meta_parquet = tmp_path / "meta.parquet"
    meta_parquet.write_bytes(b"")

    if not has_parquet_engine:
        # DataFrame.to_parquet() path in profiler_to_waypoint.py
        write_res = run(profiler, "--input", str(sample_tsv), "--format", "generic", "--output", str(out_parquet))
        assert write_res.returncode == 2, write_res.stdout + write_res.stderr
        assert "pip install pyarrow" in write_res.stderr
        assert "Traceback" not in write_res.stdout + write_res.stderr

        # pd.read_parquet() metadata path in profiler_to_waypoint.py
        meta_res = run(
            profiler, "--input", str(sample_tsv), "--format", "generic",
            "--metadata", str(meta_parquet), "--output", str(out_csv),
        )
        assert meta_res.returncode == 2, meta_res.stdout + meta_res.stderr
        assert "pip install pyarrow" in meta_res.stderr
        assert "Traceback" not in meta_res.stdout + meta_res.stderr

        # pd.read_parquet() path in vocab_coverage.py
        read_res = run(vocab, "--data", str(meta_parquet))
        assert read_res.returncode == 2, read_res.stdout + read_res.stderr
        assert "pip install pyarrow" in read_res.stderr
        assert "Traceback" not in read_res.stdout + read_res.stderr
    else:
        # Full parquet write + read round-trip succeeds when a parquet engine is installed.
        write_res = run(profiler, "--input", str(sample_tsv), "--format", "generic", "--output", str(out_parquet))
        assert write_res.returncode == 0, write_res.stdout + write_res.stderr
        load_pq = subprocess.run(
            [
                sys.executable, "-c",
                "import sys; from pathlib import Path; "
                f"sys.path.insert(0, {str(vocab.parent)!r}); "
                "import vocab_coverage; "
                f"df = vocab_coverage.load_dataframe(Path({str(out_parquet)!r})); "
                "assert {'Taxa', 'Relative Abundances'}.issubset(df.columns) "
                "and df['Taxa'].iloc[0] == ['k__Bacteria'] "
                "and df['Relative Abundances'].iloc[0] == [1.0]",
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=60, env=ENV,
        )
        assert load_pq.returncode == 0, load_pq.stdout + load_pq.stderr
