"""Tests for hpc-slurm: make_sbatch.py and parse_sacct.py (offline; no Slurm needed)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
from common import SKILLS_DIR

SKILL = SKILLS_DIR / "hpc-slurm"
MAKE = SKILL / "scripts" / "make_sbatch.py"
SACCT = SKILL / "scripts" / "parse_sacct.py"
LIMITS = {
    "gpu": {"max_time": "48:00:00", "max_cpus_per_task": 16, "max_mem": "128G", "max_gpus": 4, "max_array_size": 100}
}


def run(script: Path, *args: str, stdin: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args], capture_output=True, text=True, encoding="utf-8", input=stdin, timeout=60
    )


@pytest.fixture
def limits(tmp_path: Path) -> Path:
    p = tmp_path / "limits.json"
    p.write_text(json.dumps(LIMITS), encoding="utf-8")
    return p


def base(limits: Path, *extra: str) -> list[str]:
    return [
        "--name",
        "train",
        "--partition",
        "gpu",
        "--time",
        "12:00:00",
        "--cpus",
        "8",
        "--mem",
        "32G",
        "--command",
        "python train.py",
        "--limits",
        str(limits),
        *extra,
    ]


def test_script_written_within_limits(tmp_path: Path, limits: Path):
    out = tmp_path / "job.sbatch"
    r = run(MAKE, *base(limits, "--gpus", "1", "--gpu-type", "a100", "--module", "cuda", "--out", str(out)))
    assert r.returncode == 0, r.stderr
    text = out.read_text(encoding="utf-8")
    assert "#SBATCH --gres=gpu:a100:1" in text and "#SBATCH --partition=gpu" in text
    assert "module load cuda" in text and "set -euo pipefail" in text and "UNVERIFIED" not in text
    assert "%x_%j.out" in text


def test_array_uses_array_log_names(tmp_path: Path, limits: Path):
    r = run(MAKE, *base(limits, "--array", "1-20%5", "--json", "-"))
    rep = json.loads(r.stdout)
    assert r.returncode == 0 and rep["requested"]["array_size"] == 20
    assert "%x_%A_%a.out" in rep["script"] and "#SBATCH --array=1-20%5" in rep["script"]


@pytest.mark.parametrize("extra,key", [(["--gpus", "8"], "gpus"), (["--array", "1-500"], "array_size")])
def test_exceeding_limits_exits_1(limits: Path, extra: list[str], key: str):
    r = run(MAKE, *base(limits, *extra, "--json", "-"))
    rep = json.loads(r.stdout)
    assert r.returncode == 1 and not rep["ok"] and key in {f["key"] for f in rep["findings"]}
    assert "script" not in rep


def test_time_and_mem_limits(limits: Path):
    r = run(
        MAKE,
        "--name",
        "x",
        "--partition",
        "gpu",
        "--time",
        "2-00:00:01",
        "--mem",
        "256G",
        "--command",
        "true",
        "--limits",
        str(limits),
        "--json",
        "-",
    )
    keys = {f["key"] for f in json.loads(r.stdout)["findings"]}
    assert r.returncode == 1 and {"time", "mem"} <= keys


def test_requires_limits_or_explicit_override(tmp_path: Path):
    args = ["--name", "x", "--partition", "any", "--time", "01:00:00", "--mem", "4G", "--command", "true"]
    r = run(MAKE, *args)
    assert r.returncode == 2 and "limits" in r.stderr
    r = run(MAKE, *args, "--allow-unchecked", "--json", "-")
    rep = json.loads(r.stdout)
    assert r.returncode == 0 and rep["limits_checked"] is False and "UNVERIFIED" in rep["script"]


def test_unknown_partition_and_bad_inputs(limits: Path):
    assert run(MAKE, *base(limits)[:3], "cpu", *base(limits)[4:]).returncode == 2  # partition not in file
    assert run(MAKE, *base(limits, "--array", "x-y")).returncode == 2
    assert (
        run(
            MAKE,
            "--name",
            "bad name",
            "--partition",
            "gpu",
            "--time",
            "1:00:00",
            "--mem",
            "1G",
            "--command",
            "true",
            "--limits",
            str(limits),
        ).returncode
        == 2
    )
    assert (
        run(
            MAKE,
            "--name",
            "x",
            "--partition",
            "gpu",
            "--time",
            "abc",
            "--mem",
            "1G",
            "--command",
            "true",
            "--limits",
            str(limits),
        ).returncode
        == 2
    )


def test_parse_time_and_mem_helpers():
    sys.path.insert(0, str(SKILL / "scripts"))
    import make_sbatch as m

    assert m.parse_time("1-02:00:00") == 93600 and m.parse_time("30") == 1800 and m.parse_time("5:30") == 330
    assert m.parse_time("12:00:00") == 43200
    assert m.parse_mem_mb("2G") == 2048 and m.parse_mem_mb("512M") == 512
    assert m.array_size("0-100:10") == 11 and m.array_size("1,3,7%2") == 3


SACCT_OK = (
    "JobID|JobName|Partition|State|ExitCode|ElapsedRaw|Timelimit|ReqMem|AllocCPUS|MaxRSS\n"
    "100|train|gpu|COMPLETED|0:0|3600|02:00:00|32Gn|8|\n100.batch|batch||COMPLETED|0:0|3600||32Gn|8|2048000K\n"
)
SACCT_BAD = SACCT_OK + (
    "101|sweep_1|gpu|TIMEOUT|0:0|7200|02:00:00|4Gc|4|\n"
    "102|sweep_2|gpu|OUT_OF_MEMORY|0:125|60|01:00:00|4000Mn|2|\n"
    "102.batch|batch||OUT_OF_MEMORY|0:125|60||4000Mn|2|4096000K\n"
    "103|x|gpu|CANCELLED by 1000|0:0|5|01:00:00|1G|1|\n"
)


def test_sacct_all_completed(tmp_path: Path):
    f = tmp_path / "a.txt"
    f.write_text(SACCT_OK, encoding="utf-8")
    r = run(SACCT, str(f), "--json", "-")
    s = json.loads(r.stdout)
    j = s["jobs"][0]
    assert r.returncode == 0 and s["all_completed"] and s["n_jobs"] == 1
    assert j["max_rss_mb"] == pytest.approx(2000.0) and j["req_mem_mb"] == 32768
    assert j["time_used_fraction"] == 0.5 and s["cpu_hours"] == 8.0
    assert s["overprovisioned_memory"] == ["100"]


def test_sacct_failures_flagged():
    r = run(SACCT, "-", "--json", "-", stdin=SACCT_BAD)
    s = json.loads(r.stdout)
    states = {j["job_id"]: j for j in s["jobs"]}
    assert r.returncode == 1 and not s["all_completed"]
    assert states["101"]["state"] == "TIMEOUT" and "time limit" in states["101"]["advice"]
    assert states["101"]["req_mem_mb"] == 4096 * 4  # per-cpu ReqMem times AllocCPUS
    assert states["102"]["state"] == "OUT_OF_MEMORY" and states["102"]["mem_used_fraction"] == pytest.approx(
        1.0, abs=0.05
    )
    assert states["103"]["state"] == "CANCELLED"


def test_sacct_bad_input():
    assert run(SACCT, "-", stdin="JobID|Foo\n1|x\n").returncode == 2
    assert run(SACCT, "-", stdin="").returncode == 2
    assert run(SACCT, "nope.txt").returncode == 2


@pytest.mark.parametrize("content", ["[]", '{"gpu": 5}', '"text"'])
def test_limits_file_must_map_partitions_to_objects(tmp_path: Path, content: str):
    bad = tmp_path / "bad.json"
    bad.write_text(content, encoding="utf-8")
    r = run(MAKE, *base(bad))
    assert r.returncode == 2 and "limits file" in r.stderr
