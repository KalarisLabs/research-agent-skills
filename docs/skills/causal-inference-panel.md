---
title: "causal-inference-panel — AI agent skill for data science and ml"
description: "Estimates treatment effects from panel data with difference-in-differences and event studies - checks the panel design, chooses an estimator that is valid…"
keywords: ["difference-in-differences", "event study", "staggered adoption", "parallel trends", "pyfixest", "fixest", "Callaway-Sant'Anna", "HonestDiD", "causal inference"]
---

# `causal-inference-panel`

**Category:** [data-science-and-ml](/skills#data-science-and-ml) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** difference-in-differences, event study, staggered adoption, parallel trends, pyfixest, fixest, Callaway-Sant'Anna, HonestDiD, causal inference

## When to use it

Estimates treatment effects from panel data with difference-in-differences and event studies - checks the panel design, chooses an estimator that is valid under staggered adoption (Callaway-Sant'Anna, Sun-Abraham, imputation) instead of plain two-way fixed effects, runs pre-trend and sensitivity checks, and reports effects with the assumptions stated. Use when the user says difference-in-differences, DiD, event study, staggered adoption, TWFE, parallel trends, pre-trend, synthetic control, pyfixest, fixest, did package, diff-diff, HonestDiD, or has unit-by-period data before and after a policy, campaign or treatment rollout that only some sites or areas got, or that they got at different times. Not for randomised experiments (use statistical-analysis), not for instrumental-variable or regression-discontinuity designs with no panel, not for repeated-measures mixed models (use mixed-effects-models).

## Example requests

Ask your agent in plain language, for example:

- *"States adopted a law in 2010, 2012 and 2015; I have a state-year panel with 12 never-treated states. Estimate the effect with two-way fixed effects."*
- *"My event study pre-period coefficients are not significant so parallel trends hold, right?"*
- *"Which Python packages can do Callaway-Sant'Anna and what are their current versions?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill causal-inference-panel

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills causal-inference-panel
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `data-science-and-ml` category with `/plugin install data-science-and-ml@research-agent-skills`.

## Related

- [`mixed-effects-models`](/skills/mixed-effects-models)
- [`r-tidyverse-analysis`](/skills/r-tidyverse-analysis)
- [`statistical-analysis`](/skills/statistical-analysis)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/causal-inference-panel/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
