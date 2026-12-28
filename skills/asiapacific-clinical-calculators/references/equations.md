# Clinical Harmonization Equations & Provenance

All equations below execute locally in `scripts/harmonize_clinical.py` on synthetic,
de-identified, or aggregate study inputs. Never pass personally identifiable data.

## Reference Equations

1. **WHO Asia-Pacific vs Global BMI Cutoffs (WHO WPRO/IASO/IOTF, 2000)**
   - Asia-Pacific: Underweight `< 18.5`, Normal `18.5–22.9`, Overweight at-risk `23.0–24.9`, Obesity `>= 25.0 kg/m^2`.
   - Global comparison: Normal `18.5–24.9`, Pre-obese `25.0–29.9`, Obese `>= 30.0 kg/m^2`.
2. **CKD-EPI 2021 Race-Free Creatinine eGFR (Inker et al., NEJM 2021)**
   - Validated for adults aged `>= 18` years (`age < 18` is rejected).
   - `eGFR = 142 * min(Scr/k, 1)^alpha * max(Scr/k, 1)^(-1.200) * 0.9938^age * (1.012 if female)`
   - Female: `k = 0.7`, `alpha = -0.241`; Male: `k = 0.9`, `alpha = -0.302`.
3. **Sampson-NIH 2020 LDL-C Equation (Sampson et al., JAMA Cardiol 2020)**
   - `LDL = TC/0.948 - HDL/0.971 - (TG/8.56 + TG*(TC-HDL)/2140 - TG^2/16100) - 9.44`
   - Valid up to `TG = 800 mg/dL`; higher values return `over-tg-limit` without extrapolation.
4. **FIB-4 Index (Sterling et al., Hepatology 2006)**
   - `FIB-4 = (Age * AST) / (Platelets[10^9/L] * sqrt(ALT))`
5. **Nathan 2008 HbA1c-to-eAG Conversion (Nathan et al., Diabetes Care 2008)**
   - `eAG(mg/dL) = 28.7 * HbA1c(%) - 46.7`; `eAG(mmol/L) = eAG(mg/dL) / 18.0182`.

Formula cross-checks and bilingual unit definitions are adapted from the open
CC-BY-4.0 Health Vietnam specification repository:
<https://github.com/healthvietnam/healthvietnam.com>.
