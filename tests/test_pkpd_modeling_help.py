"""Four pkpd-modeling scripts must show their options without numpy or scipy, and say how to install them."""

import ast
import math
import os
import subprocess
import sys

import pytest
from script_inventory import SKILLS, help_testable

SCRIPTS_DIR = SKILLS / "pkpd-modeling" / "scripts"
TDM = ["--model", "vancomycin-adult", "--weight", "80", "--crcl", "75", "--dose", "1500", "--interval", "12",
       "--level", "18.2@11.5", "--level", "42@1.5"]
# A real invocation for each script. The two input files are written by `_write_inputs`.
ARGS = {
    "bioequivalence": ["--power", "--cv", "0.25"],
    "exposure_response": ["--emax", "-i", "exposure.csv"],
    "fit_compartmental": ["-i", "profile.csv", "--dose", "100"],
    "tdm_bayes": TDM,
}
HIDDEN = ("numpy", "scipy")


def _run(tmp_path, name, *args, hide=()):
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    if hide:
        # These modules hide a numpy or scipy that is installed here.
        blockers = tmp_path / "blockers"
        blockers.mkdir(exist_ok=True)
        for module in hide:
            (blockers / f"{module}.py").write_text(
                f"raise ImportError(\"No module named '{module}'\")\n", encoding="utf-8"
            )
        env["PYTHONPATH"] = str(blockers)
    return subprocess.run([sys.executable, str(SCRIPTS_DIR / f"{name}.py"), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=120, cwd=tmp_path, env=env)


def _write_inputs(tmp_path):
    # One-compartment IV bolus, CL = 5 and V = 20, with a small fixed wobble so the fit has residuals.
    times = [0.25, 0.5, 1, 2, 3, 4, 6, 8, 12]
    wobble = [1.02, 0.97, 1.01, 0.99, 1.03, 0.98, 1.01, 0.97, 1.02]
    profile = [f"{t},{100 / 20 * math.exp(-0.25 * t) * w:.5f}" for t, w in zip(times, wobble, strict=True)]
    (tmp_path / "profile.csv").write_text("time,conc\n" + "\n".join(profile) + "\n", encoding="utf-8")
    # Emax curve with E0 = 2, Emax = 10 and EC50 = 15.
    exposures = [1, 2, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128]
    curve = [f"{x},{(2 + 10 * x / (15 + x)) * w:.5f}" for x, w in zip(exposures, wobble[:6] + wobble[:6], strict=True)]
    (tmp_path / "exposure.csv").write_text("exposure,response\n" + "\n".join(curve) + "\n", encoding="utf-8")


@pytest.mark.parametrize("name", sorted(ARGS))
def test_help_works_without_numpy_and_scipy(tmp_path, name):
    assert help_testable(SCRIPTS_DIR / f"{name}.py")
    result = _run(tmp_path, name, "--help", hide=HIDDEN)
    assert result.returncode == 0, result.stderr
    assert "usage:" in result.stdout
    assert "--format" in result.stdout


@pytest.mark.parametrize("missing", HIDDEN)
@pytest.mark.parametrize("name", sorted(ARGS))
def test_a_real_run_without_a_package_says_how_to_install_it(tmp_path, name, missing):
    result = _run(tmp_path, name, *ARGS[name], hide=(missing,))
    assert result.returncode == 2, result.stderr
    assert f"{name}.py needs numpy and scipy" in result.stderr
    assert "uv pip install numpy scipy" in result.stderr
    assert "Traceback" not in result.stderr
    assert result.stdout == ""


@pytest.mark.parametrize("name", sorted(ARGS))
def test_every_late_import_is_declared_global(name):
    # The rest of the module uses these names, so an import that stays local to the loader would break a real run.
    # This check needs neither package, so it also runs where the test below is skipped.
    tree = ast.parse((SCRIPTS_DIR / f"{name}.py").read_text(encoding="utf-8"))
    loader = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_load_dependencies")
    declared = {n for node in ast.walk(loader) if isinstance(node, ast.Global) for n in node.names}
    imported = {
        alias.asname or alias.name.split(".")[0]
        for node in ast.walk(loader)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    assert imported and imported == declared


@pytest.mark.parametrize("name", sorted(ARGS))
def test_a_real_run_still_works_with_the_packages(tmp_path, name):
    pytest.importorskip("numpy")
    pytest.importorskip("scipy")
    _write_inputs(tmp_path)
    result = _run(tmp_path, name, *ARGS[name])
    assert result.returncode in (0, 1), result.stderr  # 1 means the script raised findings
    assert "Traceback" not in result.stderr
    assert "NameError" not in result.stderr
    assert result.stdout.strip()
