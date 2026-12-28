"""etetoolkit scripts must support --help and --version without importing ete4, and fail clearly on real runs."""

import ast
import os
import subprocess
import sys

import pytest
from script_inventory import SKILLS, help_testable

SCRIPTS_DIR = SKILLS / "etetoolkit" / "scripts"
REAL_ARGS = {
    "quick_visualize": ["tree.nwk"],
    "tree_operations": ["stats", "tree.nwk"],
}


def _run(tmp_path, name, *args, hide_ete4=False):
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    if hide_ete4:
        blockers = tmp_path / "blockers"
        blockers.mkdir(exist_ok=True)
        (blockers / "ete4.py").write_text(
            "raise ImportError(\"No module named 'ete4'\")\n", encoding="utf-8"
        )
        env["PYTHONPATH"] = str(blockers)
    return subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / f"{name}.py"), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        cwd=tmp_path,
        env=env,
    )


@pytest.mark.parametrize("name", sorted(REAL_ARGS))
def test_help_works_without_ete4(tmp_path, name):
    assert help_testable(SCRIPTS_DIR / f"{name}.py")
    result = _run(tmp_path, name, "--help", hide_ete4=True)
    assert result.returncode == 0, result.stderr
    assert "usage:" in result.stdout


@pytest.mark.parametrize("name", sorted(REAL_ARGS))
def test_version_works_without_ete4(tmp_path, name):
    result = _run(tmp_path, name, "--version", hide_ete4=True)
    assert result.returncode == 0, result.stderr
    assert "ETE" in result.stdout


@pytest.mark.parametrize("name", sorted(REAL_ARGS))
def test_real_run_without_ete4_shows_install_hint(tmp_path, name):
    (tmp_path / "tree.nwk").write_text("(A:1,B:1);\n", encoding="utf-8")
    result = _run(tmp_path, name, *REAL_ARGS[name], hide_ete4=True)
    assert result.returncode != 0
    assert 'ETE 4 is required. Install it with: uv pip install "ete4==4.4.0"' in result.stderr
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize("name", sorted(REAL_ARGS))
def test_ete4_version_uses_metadata_not_import(name):
    tree = ast.parse((SCRIPTS_DIR / f"{name}.py").read_text(encoding="utf-8"))
    helper = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_ete4_version")
    imported_modules = set()
    for node in ast.walk(helper):
        if isinstance(node, ast.Import):
            imported_modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported_modules.add(node.module)
    assert "ete4" not in imported_modules
    assert "importlib.metadata" in imported_modules
