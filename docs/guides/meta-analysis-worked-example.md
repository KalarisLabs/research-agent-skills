---
title: A meta-analysis you can rerun, on the BCG vaccine trials
description: Pool the 13 BCG vaccine trials from an extraction sheet to a forest plot with the meta-analysis skill's scripts, and check every number against metafor.
---

# A meta-analysis you can rerun

The `meta-analysis` skill has scripts that reproduce metafor's random-effects model. This page runs
them on the 13 BCG vaccine trials against tuberculosis (`dat.bcg`, published with the
[metadat R package](https://wviechtb.github.io/metadat/reference/dat.bcg.html)), so you can check every
number yourself. Run the commands from the root of a clone of this repository.

The scripts need only Python 3.9 or later. The forest plot also needs matplotlib (`pip install matplotlib`).

## 1. The extraction sheet

[`bcg.csv`](../assets/bcg.csv) has one row per trial: tuberculosis cases (`ai`) and non-cases (`bi`) among
the vaccinated, the same for the controls (`ci`, `di`), the absolute latitude of the trial (`ablat`) and
the publication `year`.

## 2. Effect sizes

```bash
python skills/meta-analysis/scripts/effect_sizes.py docs/assets/bcg.csv --measure RR --out es.csv
```

```text
computed 13 of 13 rows (RR)
```

`es.csv` now also has `yi`, the log risk ratio, and `vi`, its sampling variance.

## 3. Pool the trials

```bash
python skills/meta-analysis/scripts/meta_pool.py es.csv --json
```

```json
{
  "model": "REML",
  "test": "z",
  "k": 13,
  "p": 1,
  "tau2": 0.31324325808049014,
  "tau": 0.5596813897928804,
  "se_tau2": 0.16642575281202585,
  "I2": 92.22138452016763,
  "H2": 12.855758233488993,
  "QE": 152.23300806934913,
  "QE_df": 12,
  "QE_p": 1.9967646030065805e-26,
  "coefficients": [
    {
      "name": "intrcpt",
      "estimate": -0.7145323420937723,
      "se": 0.17978151609242451,
      "stat": -3.974448306056312,
      "pval": 7.054258103878466e-05,
      "ci_lb": -1.0668976387209324,
      "ci_ub": -0.36216704546661216
    }
  ],
  "converged": true,
  "iterations": 6,
  "warnings": [],
  "pred": {
    "pred": -0.7145323420937723,
    "ci_lb": -1.0668976387209324,
    "ci_ub": -0.36216704546661216,
    "pi_lb": -1.8666922177375178,
    "pi_ub": 0.4376275335499734
  }
}
```

The estimates are log risk ratios. Exponentiated, the pooled risk ratio is 0.4894, with a 95% confidence
interval of 0.3441 to 0.6962 and a 95% prediction interval of 0.1546 to 1.5490. Vaccination halved the risk
on average, but heterogeneity is large (I² = 92%), and the prediction interval includes no effect.

### Does latitude or year explain the differences?

```bash
python skills/meta-analysis/scripts/meta_pool.py es.csv --mods ablat,year
```

```text
REML k=13 tau2=0.1108 I2=71.98% QE(10)=28.3251 p=0.0016009744246651388
     intrcpt   -3.5454 se=29.0956 p=0.903 [-60.5717, 53.4810]
       ablat   -0.0280 se=0.0102 p=0.006198 [-0.0481, -0.0080]
        year    0.0019 se=0.0147 p=0.8966 [-0.0269, 0.0307]
```

Latitude does: the effect is stronger farther from the equator. Year adds little. With `--json`, the same
fit reports `R2` = 64.63% of the between-study variance explained. This compares trials, not people, so it
does not show that latitude causes the difference.

### Forest plot

```bash
python skills/meta-analysis/scripts/meta_pool.py es.csv --forest bcg-forest.png --transf exp
```

```text
REML k=13 tau2=0.3132 I2=92.22% QE(12)=152.2330 p=1.9967646030065805e-26
     intrcpt   -0.7145 se=0.1798 p=7.054e-05 [-1.0669, -0.3622]
```

![Forest plot of the 13 BCG trials on the risk ratio scale, with the pooled estimate and prediction interval](../assets/bcg-forest.png)

## 4. Compared with metafor

The metafor values are the ones in
[`validation.md`](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/meta-analysis/references/validation.md).

| Quantity | This run | metafor |
|---|---|---|
| tau² | 0.3132 | 0.3132 |
| I², H² | 92.22%, 12.86 | 92.22%, 12.86 |
| Q(12) | 152.2330 | 152.2330 |
| Log risk ratio (se) | -0.7145 (0.1798) | -0.7145 (0.1798) |
| Risk ratio [95% CI] | 0.4894 [0.3441, 0.6962] | 0.4894 [0.3441, 0.6962] |
| 95% prediction interval | [0.1546, 1.5490] | [0.1546, 1.5490] |
| With latitude and year: tau², R² | 0.1108, 64.63% | 0.1108, 64.63% |
| QM(2) | 12.2043 | 12.2043 |

## 5. Ask an agent to do it

With the skill installed, give your agent the sheet and a prompt such as:

> Run a meta-analysis of the trials in bcg.csv. Outcome: tuberculosis cases, as risk ratios. Report the
> pooled effect with its interval, heterogeneity and a forest plot, and check whether latitude explains
> the differences between trials.

The skill makes the agent check two things that the commands above leave out:

- **Knapp-Hartung intervals** when there are fewer than 20 studies, because z intervals are too narrow.
  metafor's default is the z test, which is why the table uses it.

```bash
python skills/meta-analysis/scripts/meta_pool.py es.csv --test knha
```

```text
REML k=13 tau2=0.3132 I2=92.22% QE(12)=152.2330 p=1.9967646030065805e-26
     intrcpt   -0.7145 se=0.1808 p=0.00192 [-1.1084, -0.3206]
```

  The risk ratio stays 0.4894, and its 95% interval widens to 0.3301 to 0.7257.
- **The prediction interval**, reported with every pooled estimate. It shows where the true effect in a new
  setting could lie. Add `--json` to the Knapp-Hartung command to see it, on the log scale, under `pred`:

```json
  "pred": {
    "pred": -0.7145323420937723,
    "ci_lb": -1.1084437135957645,
    "ci_ub": -0.32062097059178,
    "pi_lb": -1.9960168340203115,
    "pi_ub": 0.5669521498327669
  }
```

  Exponentiated, `pi_lb` and `pi_ub` give 0.1359 to 1.7629.
