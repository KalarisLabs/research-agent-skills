"""Tests for r-tidyverse-analysis scripts: run_r.py (bridge) and renv_lock_check.py.

run_r.py is exercised with the Python interpreter standing in for Rscript, so the tests run on machines
without R. A real-R test runs only when Rscript is installed.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

import pytest
from common import SKILLS_DIR

SKILL = SKILLS_DIR / "r-tidyverse-analysis"
RUN_R = SKILL / "scripts" / "run_r.py"
LOCK = SKILL / "scripts" / "renv_lock_check.py"


def run(script: Path, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, encoding="utf-8",
                          cwd=cwd, timeout=120)


def fake_r(tmp_path: Path, body: str) -> Path:
    """A file run by the 'Rscript' stand-in (the Python interpreter)."""
    p = tmp_path / "analysis.R"
    p.write_text(body, encoding="utf-8")
    return p


def test_run_r_success_captures_outputs(tmp_path: Path):
    script = fake_r(tmp_path, "import os, sys, pathlib\n"
                              "out = pathlib.Path(os.environ['RUN_R_OUT_DIR'])\n"
                              "(out / 'table1.csv').write_text('term,estimate\\nx,' + sys.argv[1] + '\\n')\n"
                              "print('done')\n")
    r = run(RUN_R, str(script), "--rscript", sys.executable, "--json", str(tmp_path / "run.json"), "--", "0.5")
    assert r.returncode == 0, r.stdout + r.stderr
    res = json.loads((tmp_path / "run.json").read_text(encoding="utf-8"))
    assert res["schema"] == "run_r/1" and res["ok"] and res["status"] == "ok"
    assert [o["path"] for o in res["outputs"]] == ["table1.csv"]
    assert len(res["outputs"][0]["sha256"]) == 64
    assert res["stdout_tail"] == ["done"] and res["args"] == ["0.5"]
    assert (tmp_path / "outputs" / "table1.csv").read_text().endswith("x,0.5\n")
    assert Path(res["stdout_file"]).is_file() and res["renv"]["lockfile"] is False


def test_run_r_error_exit_1_and_error_lines(tmp_path: Path):
    script = fake_r(tmp_path, "import sys\nsys.stderr.write('Error in f(): boom\\nExecution halted\\n')\nsys.exit(1)\n")
    r = run(RUN_R, str(script), "--rscript", sys.executable)
    assert r.returncode == 1
    res = json.loads(r.stdout)
    assert res["status"] == "r_error" and res["exit_code"] == 1
    assert res["r_errors"] == ["Error in f(): boom", "Execution halted"]


def test_run_r_error_lines_include_package_build_errors_from_stdout(tmp_path: Path):
    # R CMD INSTALL, run by install.packages()/renv::install(), reports a failed build on stdout
    script = fake_r(tmp_path, "import sys\n"
                              "print('fatal error: uv.h: No such file or directory')\n"
                              "print(\"ERROR: configuration failed for package 'fs'\")\n"
                              "sys.stderr.write('Error in renv::install(missing) : package installation failed\\n')\n"
                              "sys.exit(1)\n")
    r = run(RUN_R, str(script), "--rscript", sys.executable)
    assert r.returncode == 1
    assert json.loads(r.stdout)["r_errors"] == ["Error in renv::install(missing) : package installation failed",
                                                "ERROR: configuration failed for package 'fs'"]


def test_run_r_stdout_error_lines_only_when_failed_and_never_crowded_out(tmp_path: Path):
    ok = fake_r(tmp_path, "print('ERROR: this is just text the script printed')\n")
    r = run(RUN_R, str(ok), "--rscript", sys.executable)
    assert r.returncode == 0 and json.loads(r.stdout)["r_errors"] == []
    noisy = fake_r(tmp_path, "import sys\n"
                             "print(\"ERROR: configuration failed for package 'fs'\")\n"
                             "sys.stderr.write('Error: step\\n' * 30)\n"
                             "sys.exit(1)\n")
    errs = json.loads(run(RUN_R, str(noisy), "--rscript", sys.executable).stdout)["r_errors"]
    assert len(errs) == 21 and errs[-1] == "ERROR: configuration failed for package 'fs'"


def test_run_r_timeout_kills(tmp_path: Path):
    script = fake_r(tmp_path, "import time\ntime.sleep(30)\n")
    r = run(RUN_R, str(script), "--rscript", sys.executable, "--timeout", "1")
    assert r.returncode == 1
    res = json.loads(r.stdout)
    assert res["status"] == "timeout" and res["timed_out"] is True and res["duration_s"] < 25


def test_run_r_missing_rscript_exit_2(tmp_path: Path):
    script = fake_r(tmp_path, "print(1)\n")
    r = run(RUN_R, str(script), "--rscript", str(tmp_path / "no-such-Rscript"))
    assert r.returncode == 2
    res = json.loads(r.stdout)
    assert res["status"] == "rscript_missing"
    hosts = {urlparse(u).hostname for u in re.findall(r"https?://[^\s)]+", res["message"])}
    assert any(h == "cran.r-project.org" for h in hosts)


def test_run_r_missing_script_exit_2(tmp_path: Path):
    r = run(RUN_R, str(tmp_path / "absent.R"), "--rscript", sys.executable)
    assert r.returncode == 2 and json.loads(r.stdout)["status"] == "bad_input"


def test_run_r_vanilla_flags_renv_skip(tmp_path: Path):
    (tmp_path / "renv").mkdir()
    (tmp_path / "renv" / "activate.R").write_text("# stub\n")
    (tmp_path / "renv.lock").write_text("{}")
    script = fake_r(tmp_path, "print('x')\n")
    # Python does not accept --vanilla, so only the JSON renv block is asserted.
    r = run(RUN_R, str(script), "--rscript", sys.executable, "--vanilla")
    res = json.loads(r.stdout)
    assert res["renv"] == {"lockfile": True, "activate_script": True, "vanilla_skips_renv": True}


@pytest.mark.skipif(shutil.which("Rscript") is None, reason="Rscript not installed")
def test_run_r_with_real_r(tmp_path: Path):
    script = tmp_path / "real.R"
    script.write_text('out <- Sys.getenv("RUN_R_OUT_DIR"); writeLines("ok", file.path(out, "a.txt"))\n')
    r = run(RUN_R, str(script), "--json", str(tmp_path / "run.json"))
    assert r.returncode == 0, r.stdout
    assert json.loads(r.stdout)["outputs"][0]["path"] == "a.txt"


LOCKFILE = {"R": {"Version": "4.6.2", "Repositories": [{"Name": "CRAN", "URL": "https://cloud.r-project.org"}]},
            "Packages": {"dplyr": {"Package": "dplyr", "Version": "1.2.1", "Source": "Repository"},
                         "mypkg": {"Package": "mypkg", "Version": "0.1", "Source": "Local"}}}


def test_renv_lock_check_ok_with_warning(tmp_path: Path):
    p = tmp_path / "renv.lock"
    p.write_text(json.dumps(LOCKFILE))
    r = run(LOCK, str(p), "--require", "dplyr", "--expect-r", "4.6", "--json")
    assert r.returncode == 0, r.stdout
    rep = json.loads(r.stdout)
    assert rep["r_version"] == "4.6.2" and rep["packages"] == 2
    assert [f["code"] for f in rep["findings"]] == ["non-reproducible-source"]


def test_renv_lock_check_missing_package_and_r_mismatch(tmp_path: Path):
    p = tmp_path / "renv.lock"
    p.write_text(json.dumps(LOCKFILE))
    r = run(LOCK, str(p), "--require", "dplyr,marginaleffects", "--expect-r", "4.5", "--json")
    assert r.returncode == 1
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert {"missing-package", "r-version-mismatch"} <= codes


def test_renv_lock_check_bad_json_exit_2(tmp_path: Path):
    p = tmp_path / "renv.lock"
    p.write_text("{not json")
    assert run(LOCK, str(p)).returncode == 2
    assert run(LOCK, str(tmp_path / "missing.lock")).returncode == 2
