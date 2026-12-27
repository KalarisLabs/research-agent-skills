---
name: asiapacific-clinical-calculators
description: Harmonize SI/US lab units and compute WHO Asia-Pacific BMI, CKD-EPI 2021 eGFR, FIB-4, Sampson-NIH 2020 LDL-C, and Nathan HbA1c eAG in synthetic or aggregate cohort studies. Use when harmonizing international clinical datasets, validating study calculators, or checking Asia-Pacific anthropometric strata. Not for patient care, bedside dosing, or survival plans; use clinical-decision-support or clinical-reports instead.
license: MIT
compatibility: Python 3.11+ standard library only; local files only; zero network calls.
metadata:
  version: '1.0'
  category: clinical-and-health
  maintainer: Kalaris Labs
  last-reviewed: '2026-12-27'
  review-interval-days: '180'
  status: active
  tags: clinical research, asia-pacific, lab units, bmi, egfr, fib-4, epidemiology
---

# Asia-Pacific Clinical Research Calculators and Unit Harmonizer

Deterministic offline calculations and SI/US unit harmonization for **synthetic, de-identified, or aggregate epidemiologic research only**. Never pass personal identifiers or use outputs for live patient care. Formula cross-checks draw on the open MIT/CC-BY-4.0 reference specifications maintained by [Health Vietnam](https://github.com/healthvietnam/healthvietnam.com) and peer-reviewed primary literature (`references/equations.md`).

## When to use / when not

- Use when harmonizing mixed SI (`umol/L`, `mmol/L`) and US (`mg/dL`) study datasets for cohort comparison.
- Use when stratifying adult research cohorts under WHO Asia-Pacific (WPRO 2000) vs global WHO BMI cutoffs.
- Use when computing deterministic CKD-EPI 2021 eGFR, FIB-4, Sampson-NIH 2020 LDL-C, or Nathan eAG values offline.
- Not for patient-specific diagnosis, treatment selection, triage, or dosing; stop and route to a licensed clinician.
- Not for survival-analysis plans, GRADE evidence tables, or model calibration governance; use `clinical-decision-support` instead.
- Not for CONSORT/STROBE/CARE study reporting; use `clinical-reports` instead.

## Intake

| Input | Why | If missing |
|---|---|---|
| JSON payload of synthetic or aggregate study records (`input.json`) | Required by `scripts/harmonize_clinical.py` | Ask the user for synthetic/aggregate inputs; stop until supplied |
| Target calculators (`unit_conversions`, `bmi_check`, `egfr_2021`, `fib4`, `ldl_sampson`, `hba1c_eag`) | Selects equations and unit conversions | Run only sections present in `input.json`; mark others `not-applicable` |
| Confirmation of zero PHI (`patient_id`, `mrn`, `name`, `dob`, etc. absent) | Script rejects identifier keys as a privacy guardrail | Ask user to remove identifiers and supply anonymized cohort fixtures |

## Rules

1. NEVER supply real patient names, MRNs, emails, phone numbers, dates of birth, or free-text identifiers in inputs.
2. NEVER quote clinical cutoff thresholds, conversion factors, or equation coefficients from memory; read `references/facts.yaml` and verify each threshold at its primary `source` URL. If an external source cannot be checked, write `[UNVERIFIED: reason]` and continue without guessing.
3. MUST run `python scripts/harmonize_clinical.py input.json --json report.json`; never compute formulas by mental arithmetic.
4. NEVER extrapolate Sampson-NIH 2020 LDL-C when triglycerides exceed `800 mg/dL`; report `over-tg-limit`.
5. Do not stop until the Verification gate passes (or at most 2 fix loops exhaust).

## Verify first

Re-check these dated specifications in `references/facts.yaml` before finalizing research outputs. Past-expiry entries count as unverified.

| Fact | Where to check | How | facts.yaml key |
|---|---|---|---|
| WHO Asia-Pacific BMI overweight (`>=23.0`) and obesity (`>=25.0`) thresholds | WHO WPRO/IASO/IOTF 2000 report | Read `references/facts.yaml` and verify at source URL | `wpro.bmi.overweight_obese_2000` |
| Race-free CKD-EPI 2021 creatinine coefficients | Inker et al., NEJM 2021 | Verify primary publication URL | `ckdepi.creatinine.2021` |
| Sampson-NIH 2020 triglyceride validity ceiling (`800 mg/dL`) | Sampson et al., JAMA Cardiol 2020 | Verify primary publication URL | `sampson.ldl.2020_max_tg` |
| FIB-4 index formulation | Sterling et al., Hepatology 2006 | Verify primary publication URL | `fib4.sterling.2006` |
| Nathan 2008 HbA1c-to-eAG regression coefficients | Nathan et al., Diabetes Care 2008 | Verify primary publication URL | `nathan.hba1c.eag_2008` |
| Open-license clinical specification baseline | Health Vietnam GitHub repository | Verify public MIT/CC-BY-4.0 specification | `healthvietnam.methodology_reference` |

## Procedure

Read `references/equations.md` and `references/facts.yaml` before running step 2.

1. **Validate inputs against Intake.** Reject files containing PHI keys (`patient_id`, `mrn`, `dob`, `name`). Done when `input.json` contains only synthetic/aggregate fields.
2. **Execute offline calculator.** Run `python scripts/harmonize_clinical.py input.json --json report.json`. Expect JSON output with per-record computed metrics and status values (`verified`, `over-tg-limit`, `unverified`, `phi-rejected`, `not-applicable`).
3. **Run verification gate.** Do not stop until the Verification gate exits `0` or documents `exit 1` domain bounds cleanly.

| Script exit code | Meaning | Next action |
|---|---|---|
| `0` | all requested calculations succeeded (`verified`) | render Output contract |
| `1` | domain guard triggered (`phi-rejected`, `over-tg-limit`, or unsupported analyte `unverified`) | report flagged status explicitly without extrapolating |
| `2` | missing file, malformed JSON, or invalid numeric input | fix input schema and re-run once; else stop |

## Verification gate

Run `python scripts/harmonize_clinical.py input.json --json report.json` and verify output JSON validity with `python -c "import json; json.load(open('report.json'))"`. Done when the first command exits `0` (or `1` on an intentional domain-bound test such as `over-tg-limit`) and the second command exits `0`. Allow at most 2 fix-and-rerun loops on exit `2` before stopping and reporting the exact schema failure.

## Output contract

Report values strictly from `report.json`:

```markdown
| Label | Metric | Value | Status | Source |
|---|---|---:|---|---|
| cohort-A | wpro_2000 | overweight_at_risk (23.0-24.9) | verified | `references/facts.yaml#wpro.bmi.overweight_obese_2000`, `scripts/harmonize_clinical.py` |
| cohort-B | ldl_sampson | null | over-tg-limit | `references/facts.yaml#sampson.ldl.2020_max_tg` (`TG > 800 mg/dL`) |

Not checked: patient-level clinical context, bedside applicability, or post-expiry remote journal fetches.
```

Allowed statuses: `verified` | `over-tg-limit` | `unverified` | `phi-rejected` | `not-applicable`. Always include a `Not checked:` line, even when empty.

## Stop and escalate

| Situation | Action |
|---|---|
| Payload triggers `phi-rejected` (exit `1`) | Stop immediately, report the rejected identifier keys, and request anonymized synthetic/aggregate data |
| Triglycerides > `800 mg/dL` triggers `over-tg-limit` (exit `1`) | Do not estimate LDL-C; state that ultracentrifugation or direct assay documentation is required |
| Unsupported analyte unit conversion requested (`unverified`) | Report `[UNVERIFIED: unsupported analyte]` without inventing a molar conversion factor |
| Request asks for bedside diagnosis or patient dosing | Stop and state this tool is research-only; refer to a licensed healthcare clinician |

## Worked example

Input (`sample.json`):

```json
{"label": "synthetic-cohort-1", "bmi_check": {"weight_kg": 66, "height_cm": 168}, "egfr_2021": {"creatinine_mg_dl": 0.9, "age": 52, "sex": "female"}}
```

Command -> Output: running `python scripts/harmonize_clinical.py sample.json --json report.json` exits `0` -> outputs BMI `23.38` (`overweight_at_risk (23.0-24.9)` under WPRO 2000 vs `normal (18.5-24.9)` under global WHO) and CKD-EPI 2021 eGFR `76.9` mL/min/1.73 m^2 (`verified`).

Unverified / boundary case: passing `{"label": "high-tg", "ldl_sampson": {"tc_mg_dl": 260, "hdl_mg_dl": 38, "tg_mg_dl": 950}}` exits `1` -> outputs `status: over-tg-limit` with `ldl_mg_dl: null` (cannot compute past `800 mg/dL`).

## Known traps

- Mixing creatinine units (`88.4 umol/L` vs `0.9 mg/dL`) without harmonizing first inflates CKD-EPI eGFR errors tenfold (observed 2026-12-27). Always convert via `unit_conversions` first.
- Applying global WHO BMI overweight threshold (`>= 25.0 kg/m^2`) misclassifies East and Southeast Asian participants in the `23.0-24.9 kg/m^2` risk stratum as normal weight (observed 2026-12-27).

## Related skills

| Skill | Switch when |
|---|---|
| `clinical-decision-support` | drafting survival-analysis plans, GRADE evidence profiles, or biomarker governance artifacts |
| `clinical-reports` | writing CONSORT, STROBE, or CARE research reports |
| `medchem` | computing molecular descriptors or RDKit properties rather than clinical lab metrics |
| `biostatistics` | running broader statistical hypothesis tests or regression models |
