"""Harmonize SI/US lab units and compute research clinical equations offline.

Deterministic standard-library tool for synthetic, de-identified, or aggregate
epidemiologic study cohorts. Not for bedside patient care or live clinical use.

Usage:
    python scripts/harmonize_clinical.py input.json
    python scripts/harmonize_clinical.py input.json --json report.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

PHI_KEYS = {
    "patient_id",
    "patient_name",
    "name",
    "full_name",
    "mrn",
    "ssn",
    "national_id",
    "dob",
    "date_of_birth",
    "email",
    "phone",
    "address",
}

SI_TO_US_FACTORS: dict[str, tuple[float, str, str]] = {
    "creatinine": (1.0 / 88.4, "umol/L", "mg/dL"),
    "glucose": (18.0182, "mmol/L", "mg/dL"),
    "total_cholesterol": (38.67, "mmol/L", "mg/dL"),
    "ldl": (38.67, "mmol/L", "mg/dL"),
    "hdl": (38.67, "mmol/L", "mg/dL"),
    "triglycerides": (88.57, "mmol/L", "mg/dL"),
}


def _finite_float(val: Any, field: str) -> float:
    """Parse val as a finite float, rejecting NaN, Inf, booleans, and non-numeric values."""
    if isinstance(val, bool):
        raise ValueError(f"{field} must be numeric, not boolean.")
    num = float(val)
    if not math.isfinite(num):
        raise ValueError(f"{field} must be a finite number.")
    return num


def _ensure_finite(val: float, field: str) -> float:
    """Ensure a computed floating-point result has not overflowed to Inf or NaN."""
    if not math.isfinite(val):
        raise ValueError(f"{field} overflowed to a non-finite value.")
    return val


def _label_phi_matches(label: str) -> list[str]:
    """Return identifier marker tokens found inside a synthetic label string."""
    low = label.lower()
    hits: list[str] = []
    if "@" in label:
        hits.append("label:@")
    for tok in ("mrn ", "mrn:", "ssn ", "ssn:", "patient:", "dob:"):
        if tok in low:
            hits.append(f"label:{tok.strip()}")
    return hits


def find_phi_issues(payload: Any) -> list[str]:
    """Detect forbidden identifier keys and identifier-bearing labels in a JSON payload."""
    found: set[str] = set()
    if isinstance(payload, dict):
        for k, v in payload.items():
            key_str = str(k).strip()
            if key_str.lower() in PHI_KEYS:
                found.add(key_str)
            if key_str.lower() == "label" and isinstance(v, str):
                found.update(_label_phi_matches(v))
            found.update(find_phi_issues(v))
    elif isinstance(payload, list):
        for item in payload:
            found.update(find_phi_issues(item))
    return sorted(found)


def find_phi_keys(payload: Any) -> list[str]:
    """Backward-compatible wrapper returning detected PHI keys and label markers."""
    return find_phi_issues(payload)


def classify_bmi_wpro(bmi: float) -> dict[str, str]:
    """Return WHO Asia-Pacific (WPRO 2000) and WHO Global BMI band labels."""
    if bmi < 18.5:
        wpro = "underweight (<18.5)"
        global_cat = "underweight (<18.5)"
    elif bmi < 23.0:
        wpro = "normal (18.5-22.9)"
        global_cat = "normal (18.5-24.9)"
    elif bmi < 25.0:
        wpro = "overweight_at_risk (23.0-24.9)"
        global_cat = "normal (18.5-24.9)"
    elif bmi < 30.0:
        wpro = "obese_asia_pacific (>=25.0)"
        global_cat = "pre_obese (25.0-29.9)"
    else:
        wpro = "obese_asia_pacific (>=25.0)"
        global_cat = "obese (>=30.0)"
    return {"wpro_2000": wpro, "who_global": global_cat}


def calc_egfr_2021(creatinine_mg_dl: float, age: float, sex: str) -> float:
    """Compute race-free CKD-EPI 2021 creatinine eGFR (mL/min/1.73 m^2) for adults >= 18."""
    if creatinine_mg_dl <= 0:
        raise ValueError("creatinine_mg_dl must be > 0.")
    if age < 18.0:
        raise ValueError("CKD-EPI 2021 eGFR is validated for adults aged >= 18 years.")
    sex_norm = sex.strip().lower()
    if sex_norm not in {"f", "female", "m", "male"}:
        raise ValueError(f"Unsupported sex value: {sex!r}")
    is_female = sex_norm in {"f", "female"}
    kappa = 0.7 if is_female else 0.9
    alpha = -0.241 if is_female else -0.302
    sex_factor = 1.012 if is_female else 1.0
    ratio = creatinine_mg_dl / kappa
    try:
        egfr = (
            142.0
            * (min(ratio, 1.0) ** alpha)
            * (max(ratio, 1.0) ** -1.200)
            * (0.9938**age)
            * sex_factor
        )
    except OverflowError as exc:
        raise ValueError("CKD-EPI 2021 calculation overflowed.") from exc
    return _ensure_finite(egfr, "egfr_2021")


def calc_fib4(age: float, ast_u_l: float, alt_u_l: float, platelets_10e9_l: float) -> float:
    """Compute FIB-4 hepatic fibrosis research index."""
    if age <= 0 or ast_u_l < 0 or alt_u_l <= 0 or platelets_10e9_l <= 0:
        raise ValueError("age, ALT, and platelet count must be > 0 and AST >= 0.")
    denom = platelets_10e9_l * math.sqrt(alt_u_l)
    if denom == 0.0:
        raise ValueError("FIB-4 denominator underflowed to zero.")
    return _ensure_finite((age * ast_u_l) / denom, "fib4_score")


def calc_ldl_sampson(tc_mg_dl: float, hdl_mg_dl: float, tg_mg_dl: float) -> tuple[float | None, str]:
    """Compute Sampson-NIH 2020 LDL-C (mg/dL); rejects TG > 800 mg/dL."""
    if tg_mg_dl > 800.0:
        return None, "over-tg-limit"
    if tc_mg_dl <= 0 or hdl_mg_dl < 0 or tg_mg_dl < 0:
        raise ValueError("Lipid inputs must be non-negative (TC > 0).")
    non_hdl = _ensure_finite(tc_mg_dl - hdl_mg_dl, "non_hdl_c")
    try:
        ldl = (
            (tc_mg_dl / 0.948)
            - (hdl_mg_dl / 0.971)
            - ((tg_mg_dl / 8.56) + ((tg_mg_dl * non_hdl) / 2140.0) - ((tg_mg_dl**2) / 16100.0))
            - 9.44
        )
    except OverflowError as exc:
        raise ValueError("Sampson LDL-C calculation overflowed.") from exc
    return max(0.0, _ensure_finite(ldl, "ldl_mg_dl")), "verified"


def calc_eag_nathan(hba1c_pct: float) -> dict[str, float]:
    """Compute Nathan 2008 estimated average glucose (mg/dL and mmol/L) from HbA1c %."""
    if not (2.0 <= hba1c_pct <= 25.0):
        raise ValueError("HbA1c % out of valid analytical range (2.0-25.0).")
    mg_dl = _ensure_finite(28.7 * hba1c_pct - 46.7, "eag_mg_dl")
    mmol_l = _ensure_finite(mg_dl / 18.0182, "eag_mmol_l")
    return {"eag_mg_dl": round(mg_dl, 1), "eag_mmol_l": round(mmol_l, 2)}


def process_record(record: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    """Run requested harmonizations/equations on one synthetic or aggregate record."""
    label = str(record.get("label", "unlabeled-sample"))
    if _label_phi_matches(label):
        raise ValueError("label appears to contain personal identifier markers; use synthetic labels only.")
    out: dict[str, Any] = {"label": label, "results": {}, "status": "verified"}
    has_failure = False

    if "unit_conversions" in record:
        conv_out: dict[str, Any] = {}
        for idx, item in enumerate(record["unit_conversions"]):
            analyte = str(item["analyte"]).strip().lower()
            val = _finite_float(item["value"], f"unit_conversions[{idx}].value")
            direction = str(item.get("direction", "si_to_us")).strip().lower()
            if direction not in {"si_to_us", "us_to_si"}:
                raise ValueError(f"Unsupported conversion direction: {direction!r}; use 'si_to_us' or 'us_to_si'.")
            if analyte not in SI_TO_US_FACTORS:
                conv_out[analyte] = {"status": "unverified", "reason": "unsupported analyte"}
                has_failure = True
                if out["status"] == "verified":
                    out["status"] = "unverified"
                continue
            if analyte in conv_out:
                raise ValueError(
                    f"Duplicate analyte {analyte!r} in unit_conversions; split multiple samples into separate records."
                )
            factor, si_u, us_u = SI_TO_US_FACTORS[analyte]
            converted = _ensure_finite(
                val * factor if direction == "si_to_us" else val / factor,
                f"unit_conversions[{idx}].converted",
            )
            out_unit = us_u if direction == "si_to_us" else si_u
            conv_out[analyte] = {
                "input": val,
                "converted": round(converted, 2),
                "unit": out_unit,
                "status": "verified",
            }
        out["results"]["unit_conversions"] = conv_out

    if "bmi_check" in record:
        b = record["bmi_check"]
        w_kg = _finite_float(b["weight_kg"], "weight_kg")
        h_cm = _finite_float(b["height_cm"], "height_cm")
        if w_kg <= 0 or h_cm <= 0:
            raise ValueError("weight_kg and height_cm must be positive.")
        try:
            height_m_sq = (h_cm / 100.0) ** 2
        except OverflowError as exc:
            raise ValueError("height_cm overflowed during BMI calculation.") from exc
        if height_m_sq == 0.0:
            raise ValueError("height_cm underflowed to zero during BMI calculation.")
        bmi = _ensure_finite(w_kg / height_m_sq, "bmi")
        out["results"]["bmi"] = {"bmi": round(bmi, 2), "status": "verified", **classify_bmi_wpro(bmi)}

    if "egfr_2021" in record:
        e = record["egfr_2021"]
        val = calc_egfr_2021(
            _finite_float(e["creatinine_mg_dl"], "creatinine_mg_dl"),
            _finite_float(e["age"], "age"),
            str(e["sex"]),
        )
        out["results"]["egfr_2021"] = {"egfr_ml_min_1_73m2": round(val, 1), "status": "verified"}

    if "fib4" in record:
        f = record["fib4"]
        val = calc_fib4(
            _finite_float(f["age"], "age"),
            _finite_float(f["ast_u_l"], "ast_u_l"),
            _finite_float(f["alt_u_l"], "alt_u_l"),
            _finite_float(f["platelets_10e9_l"], "platelets_10e9_l"),
        )
        out["results"]["fib4"] = {"fib4_score": round(val, 2), "status": "verified"}

    if "ldl_sampson" in record:
        s = record["ldl_sampson"]
        ldl_val, st = calc_ldl_sampson(
            _finite_float(s["tc_mg_dl"], "tc_mg_dl"),
            _finite_float(s["hdl_mg_dl"], "hdl_mg_dl"),
            _finite_float(s["tg_mg_dl"], "tg_mg_dl"),
        )
        if st != "verified":
            has_failure = True
            out["status"] = st
        out["results"]["ldl_sampson"] = {
            "ldl_mg_dl": round(ldl_val, 1) if ldl_val is not None else None,
            "status": st,
        }

    if "hba1c_eag" in record:
        h = record["hba1c_eag"]
        eag_res = calc_eag_nathan(_finite_float(h["hba1c_pct"], "hba1c_pct"))
        out["results"]["hba1c_eag"] = {"status": "verified", **eag_res}

    if not out["results"]:
        out["status"] = "not-applicable"
    return out, has_failure


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Harmonize SI/US lab units and compute research clinical equations.")
    ap.add_argument("input", type=Path, help="Path to JSON payload containing synthetic/aggregate research inputs.")
    ap.add_argument("--json", type=Path, help="Optional path to write structured JSON report.")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.input.is_file():
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        return 2
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Error reading JSON input: {exc}", file=sys.stderr)
        return 2

    phi_hits = find_phi_keys(payload)
    if phi_hits:
        report = {
            "status": "phi-rejected",
            "rejected_keys": phi_hits,
            "message": "Personal identifiers are not allowed; supply synthetic or aggregate data only.",
        }
        if args.json:
            args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2), file=sys.stderr)
        return 1

    records = payload["records"] if isinstance(payload, dict) and "records" in payload else payload
    if isinstance(records, dict):
        records = [records]
    if not isinstance(records, list) or not records:
        print("Error: input JSON must contain a non-empty object or list of records.", file=sys.stderr)
        return 2

    results: list[dict[str, Any]] = []
    any_fail = False
    try:
        for rec in records:
            if not isinstance(rec, dict):
                raise ValueError("Each record must be a JSON object.")
            res, failed = process_record(rec)
            results.append(res)
            any_fail = any_fail or failed
    except (KeyError, TypeError, ValueError) as exc:
        print(f"Invalid input field: {exc}", file=sys.stderr)
        return 2

    summary = {"status": "check-failed" if any_fail else "verified", "records": results}
    text = json.dumps(summary, indent=2)
    if args.json:
        args.json.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
