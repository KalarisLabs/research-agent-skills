"""Tests for the command line of skills/statistical-power/scripts/power.py.

The calculations need statsmodels and scipy, so those tests are skipped where the packages are missing.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys

import pytest
from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "statistical-power" / "scripts" / "power.py"


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)


def run_without_packages(tmp_path, *args):
    """Run the script with numpy, scipy and statsmodels hidden, whether or not they are installed."""
    launcher = tmp_path / "launcher.py"
    launcher.write_text(
        "import runpy, sys\n"
        "for name in ('numpy', 'scipy', 'statsmodels'):\n"
        "    sys.modules[name] = None\n"
        "sys.argv = sys.argv[1:]\n"
        "runpy.run_path(sys.argv[0], run_name='__main__')\n",
        encoding="utf-8",
    )
    return subprocess.run(
        [sys.executable, str(launcher), str(SCRIPT), *map(str, args)], capture_output=True, text=True
    )


@pytest.fixture
def module():
    pytest.importorskip("statsmodels")
    pytest.importorskip("scipy")
    spec = importlib.util.spec_from_file_location("statistical_power_script", SCRIPT)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


@pytest.mark.parametrize("command", [[], ["sample-size"], ["power"], ["mde"]])
def test_help_without_packages(tmp_path, command):
    p = run_without_packages(tmp_path, *command, "--help")
    assert p.returncode == 0, p.stderr
    assert "usage:" in p.stdout


@pytest.mark.parametrize("test", ["t_ind", "correlation"])
def test_missing_packages_are_named(tmp_path, test):
    p = run_without_packages(tmp_path, "sample-size", "--test", test, "--effect-size", 0.5)
    assert p.returncode == 2
    assert "uv pip install statsmodels scipy" in p.stderr and "Traceback" not in p.stderr


def test_sample_size_matches_the_function(module):
    p = run("sample-size", "--test", "t_ind", "--effect-size", 0.5, "--power", 0.80)
    assert p.returncode == 0, p.stderr
    assert module.sample_size("t_ind", effect_size=0.5, power=0.80) == 64
    assert p.stdout.strip() == "n per group = 64"

    p = run("sample-size", "--test", "anova", "--effect-size", 0.25, "--k-groups", 4)
    assert p.stdout.strip() == f"total n = {module.sample_size('anova', effect_size=0.25, k_groups=4)}"

    p = run("sample-size", "--test", "correlation", "--effect-size", 0.3, "--alpha", 0.01)
    assert p.stdout.strip() == f"total n = {module.sample_size('correlation', effect_size=0.3, alpha=0.01)}"


@pytest.mark.parametrize(
    ("test", "effect_size", "n", "options", "kwargs"),
    [
        ("t_ind", 0.5, 64, [], {"nobs1": 64}),
        ("anova", 0.25, 180, ["--k-groups", 4], {"nobs": 180, "k_groups": 4}),
        ("correlation", 0.3, 85, [], {"nobs": 85}),
    ],
)
def test_power_and_mde_match_the_functions(module, test, effect_size, n, options, kwargs):
    p = run("power", "--test", test, "--effect-size", effect_size, "--n", n, *options)
    assert p.returncode == 0, p.stderr
    assert p.stdout.strip() == f"power = {module.power(test, effect_size=effect_size, **kwargs):.4f}"

    p = run("mde", "--test", test, "--n", n, "--power", 0.9, *options)
    assert p.returncode == 0, p.stderr
    assert p.stdout.strip().endswith(f"= {module.mde(test, power=0.9, **kwargs):.4f}")


@pytest.mark.parametrize(
    ("args", "message"),
    [
        ([], "required"),
        (["sample-size", "--test", "anova", "--effect-size", "0.25"], "--k-groups"),
        (["sample-size", "--test", "t_ind", "--effect-size", "0.5", "--k-groups", "3"], "--k-groups"),
        (["sample-size", "--test", "t_ind", "--effect-size", "0"], "--effect-size"),
        (["sample-size", "--test", "correlation", "--effect-size", "1"], "--effect-size"),
        (["sample-size", "--test", "t_ind", "--effect-size", "0.5", "--power", "80"], "--power"),
        (["sample-size", "--test", "t_ind", "--effect-size", "0.5", "--power", "0.05"], "--power"),
        (["power", "--test", "t_ind", "--effect-size", "0.5", "--n", "1"], "--n"),
        (["power", "--test", "correlation", "--effect-size", "0.3", "--n", "3"], "--n"),
        (["mde", "--test", "anova", "--k-groups", "4", "--n", "4"], "--n"),
    ],
)
def test_bad_input_is_a_usage_error(args, message):
    p = run(*args)
    assert p.returncode == 2
    assert message in p.stderr.splitlines()[-1] and "Traceback" not in p.stderr


def test_values_without_a_solution_are_reported(module):
    # the required n is below the smallest n the solver can try
    p = run("sample-size", "--test", "t_ind", "--effect-size", 8)
    assert p.returncode == 1
    assert "no solution" in p.stderr and "Traceback" not in p.stderr and p.stdout == ""


def test_infinite_sample_size_has_no_solution(module):
    p = run("sample-size", "--test", "correlation", "--effect-size", 0.3, "--alpha", 1e-20)
    assert p.returncode == 1
    assert "no solution" in p.stderr and "Traceback" not in p.stderr and p.stdout == ""


def test_mde_that_misses_the_requested_power_has_no_solution(module):
    # the solver stops at its upper limit, d = 10, where the power is only 0.993
    p = run("mde", "--test", "t_ind", "--n", 2, "--power", 0.999)
    assert p.returncode == 1
    assert "no solution" in p.stderr and "Traceback" not in p.stderr and p.stdout == ""


@pytest.mark.parametrize("args", [["sample-size"], ["power", "--n", 85]])
def test_negative_correlation_gives_the_same_answer(module, args):
    negative = run(*args, "--test", "correlation", "--effect-size", -0.3)
    positive = run(*args, "--test", "correlation", "--effect-size", 0.3)
    assert negative.returncode == 0, negative.stderr
    assert negative.stdout == positive.stdout


def test_mde_accepts_small_solver_error_and_array_results(module):
    # n = 50 lands 0.000003 below the target power; for n = 1000 statsmodels returns a one-element array
    for n, alpha in ((50, 0.05), (1000, 0.2)):
        p = run("mde", "--test", "t_ind", "--n", n, "--alpha", alpha)
        assert p.returncode == 0, p.stderr
        effect_size = float(p.stdout.split("=")[1])
        assert module.power("t_ind", effect_size=effect_size, nobs1=n, alpha=alpha) == pytest.approx(0.8, abs=1e-3)


def test_very_small_effect_is_not_printed_as_zero(module):
    n = 1_000_000_000_000
    p = run("mde", "--test", "correlation", "--n", n)
    assert p.returncode == 0, p.stderr
    printed = p.stdout.split("=")[1].strip()
    assert float(printed) == pytest.approx(module.mde("correlation", nobs=n), rel=1e-3)
    # the printed value can be passed back to the power command
    p = run("power", "--test", "correlation", "--effect-size", printed, "--n", n)
    assert p.returncode == 0, p.stderr
    assert float(p.stdout.split("=")[1]) == pytest.approx(0.8, abs=1e-3)
