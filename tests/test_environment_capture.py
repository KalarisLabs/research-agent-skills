"""Tests for environment-capture scripts: capture_env.py and check_lockfiles.py (offline)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from common import SKILLS_DIR

SKILL = SKILLS_DIR / "environment-capture"
CAPTURE = SKILL / "scripts" / "capture_env.py"
LOCKS = SKILL / "scripts" / "check_lockfiles.py"


def run(script: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, encoding="utf-8",
                          timeout=120)


def test_capture_writes_json_and_markdown(tmp_path: Path):
    (tmp_path / "uv.lock").write_text("", encoding="utf-8")
    j, m = tmp_path / "env" / "e.json", tmp_path / "env" / "e.md"
    r = run(CAPTURE, "--project", str(tmp_path), "--json", str(j), "--md", str(m), "--no-packages")
    assert r.returncode == 0, r.stderr
    rec = json.loads(j.read_text(encoding="utf-8"))
    assert rec["schema"] == "capture_env/1"
    assert "uv.lock" in rec["lockfiles"]
    assert "hostname" not in rec
    assert "packages" not in rec["python"]
    assert "| Python |" in m.read_text(encoding="utf-8")


def test_capture_hostname_only_when_asked(tmp_path: Path):
    r = run(CAPTURE, "--project", str(tmp_path), "--json", "-", "--no-packages", "--include-hostname")
    assert r.returncode == 0 and "hostname" in json.loads(r.stdout)


def test_capture_missing_project_exits_2(tmp_path: Path):
    r = run(CAPTURE, "--project", str(tmp_path / "nope"))
    assert r.returncode == 2


def test_parse_nvidia_smi_new_and_old_labels():
    sys.path.insert(0, str(SKILL / "scripts"))
    import capture_env
    old = "Driver Version : 535.1\nCUDA Version : 12.2\nGPU 00000000:01:00.0\n  Product Name : NVIDIA A100\n" \
          "  FB Memory Usage\n    Total : 81920 MiB\n"
    new = old.replace("Driver Version", "KMD Version").replace("CUDA Version", "CUDA UMD Version")
    for text in (old, new):
        p = capture_env.parse_nvidia_smi_q(text)
        assert p["cuda_version"] == "12.2" and p["gpus"][0]["name"] == "NVIDIA A100"
        assert p["gpus"][0]["memory_total"] == "81920 MiB"


def test_lockfiles_flags_unpinned_and_floating_image(tmp_path: Path):
    (tmp_path / "requirements.txt").write_text("numpy==2.0.0\npandas>=2.0\nscipy\n", encoding="utf-8")
    (tmp_path / "Dockerfile").write_text("FROM python:latest\nFROM python:3.13@sha256:abc\n", encoding="utf-8")
    r = run(LOCKS, str(tmp_path), "--json")
    assert r.returncode == 1
    codes = {(f["code"], f["line"]) for f in json.loads(r.stdout)["findings"]}
    assert ("unpinned", 2) in codes and ("unpinned", 3) in codes
    assert ("floating-base-image", 1) in codes
    assert not any(c == "floating-base-image" and ln == 2 for c, ln in codes)


def test_lockfiles_clean_project_passes(tmp_path: Path):
    (tmp_path / "requirements.txt").write_text("numpy==2.0.0\n", encoding="utf-8")
    assert run(LOCKS, str(tmp_path)).returncode == 0


def test_lockfiles_pyproject_without_lock_and_r_without_renv(tmp_path: Path):
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    (tmp_path / "a.R").write_text("x <- 1\n", encoding="utf-8")
    r = run(LOCKS, str(tmp_path), "--json")
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert r.returncode == 1 and {"no-python-lock", "no-renv-lock"} <= codes


def test_lockfiles_empty_and_missing_folder(tmp_path: Path):
    r = run(LOCKS, str(tmp_path), "--json")
    assert r.returncode == 1 and json.loads(r.stdout)["findings"][0]["code"] == "no-environment-spec"
    assert run(LOCKS, str(tmp_path / "gone")).returncode == 2
