"""Offline tests for asiapacific-clinical-calculators."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "asiapacific-clinical-calculators" / "scripts" / "harmonize_clinical.py"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT), *args], text=True, capture_output=True)


def test_help() -> None:
    res = run_cli("--help")
    assert res.returncode == 0
    assert "Harmonize" in res.stdout


def test_valid_calculations(tmp_path: Path) -> None:
    inp = tmp_path / "in.json"
    out = tmp_path / "out.json"
    inp.write_text(
        json.dumps(
            {
                "label": "synthetic-1",
                "unit_conversions": [
                    {"analyte": "creatinine", "value": 88.4, "direction": "si_to_us"},
                    {"analyte": "glucose", "value": 5.55, "direction": "si_to_us"},
                ],
                "bmi_check": {"weight_kg": 66, "height_cm": 168},
                "egfr_2021": {"creatinine_mg_dl": 0.9, "age": 52, "sex": "female"},
                "fib4": {"age": 55, "ast_u_l": 42, "alt_u_l": 36, "platelets_10e9_l": 180},
                "ldl_sampson": {"tc_mg_dl": 210, "hdl_mg_dl": 48, "tg_mg_dl": 165},
                "hba1c_eag": {"hba1c_pct": 7.4},
            }
        ),
        encoding="utf-8",
    )
    res = run_cli(str(inp), "--json", str(out))
    assert res.returncode == 0, res.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["status"] == "verified"
    rec = data["records"][0]["results"]
    assert rec["unit_conversions"]["creatinine"]["converted"] == 1.0
    assert rec["unit_conversions"]["glucose"]["converted"] == 100.0
    assert rec["bmi"]["bmi"] == 23.38
    assert rec["bmi"]["wpro_2000"].startswith("overweight_at_risk")
    assert rec["bmi"]["who_global"].startswith("normal")
    assert rec["egfr_2021"]["egfr_ml_min_1_73m2"] == 76.9
    assert rec["fib4"]["fib4_score"] == 2.14
    assert rec["ldl_sampson"]["status"] == "verified"
    assert rec["ldl_sampson"]["ldl_mg_dl"] == 132.6
    assert rec["hba1c_eag"]["eag_mg_dl"] == 165.7


def test_invalid_edge_inputs_exit_two(tmp_path: Path) -> None:
    bad_cases = [
        {"egfr_2021": {"creatinine_mg_dl": 0, "age": 52, "sex": "female"}},
        {"egfr_2021": {"creatinine_mg_dl": 0.9, "age": 17, "sex": "female"}},
        {"bmi_check": {"weight_kg": "NaN", "height_cm": 170}},
        {"unit_conversions": [{"analyte": "glucose", "value": 5.55, "direction": "si_to_uss"}]},
        {"unit_conversions": [{"analyte": "glucose", "value": 1e308, "direction": "si_to_us"}]},
        {"ldl_sampson": {"tc_mg_dl": 1e308, "hdl_mg_dl": 40, "tg_mg_dl": 100}},
    ]
    for idx, payload in enumerate(bad_cases):
        p = tmp_path / f"bad_{idx}.json"
        p.write_text(json.dumps(payload), encoding="utf-8")
        res = run_cli(str(p))
        assert res.returncode == 2, f"Case {idx} expected exit 2, got {res.returncode}: {res.stdout}"


def test_over_tg_limit_exits_one(tmp_path: Path) -> None:
    inp = tmp_path / "tg.json"
    inp.write_text(json.dumps({"ldl_sampson": {"tc_mg_dl": 260, "hdl_mg_dl": 38, "tg_mg_dl": 950}}), encoding="utf-8")
    res = run_cli(str(inp))
    assert res.returncode == 1
    data = json.loads(res.stdout)
    assert data["records"][0]["results"]["ldl_sampson"]["status"] == "over-tg-limit"


def test_phi_key_and_label_rejected(tmp_path: Path) -> None:
    for idx, payload in enumerate(
        [
            {"patient_id": "123", "bmi_check": {"weight_kg": 60, "height_cm": 170}},
            {"label": "Alice Smith; MRN 12345", "bmi_check": {"weight_kg": 60, "height_cm": 170}},
        ]
    ):
        inp = tmp_path / f"phi_{idx}.json"
        out = tmp_path / f"phi_out_{idx}.json"
        inp.write_text(json.dumps(payload), encoding="utf-8")
        res = run_cli(str(inp), "--json", str(out))
        assert res.returncode == 1
        assert "phi-rejected" in res.stderr
        assert json.loads(out.read_text(encoding="utf-8"))["status"] == "phi-rejected"


def test_missing_file_exits_two(tmp_path: Path) -> None:
    res = run_cli(str(tmp_path / "does_not_exist.json"))
    assert res.returncode == 2
