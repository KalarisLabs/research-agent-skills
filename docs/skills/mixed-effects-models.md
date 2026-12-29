---
title: "mixed-effects-models — AI agent skill for data science and ml"
description: "Fits and reports linear and generalized mixed-effects (LMM, GLMM, multilevel, hierarchical, repeated-measures) models with random intercepts and slopes for…"
keywords: ["mixed models", "lme4", "lmer", "glmmTMB", "random effects", "multilevel", "repeated measures", "ICC", "emmeans", "statsmodels MixedLM", "hierarchical model"]
---

# `mixed-effects-models`

**Category:** [data-science-and-ml](/skills#data-science-and-ml) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** mixed models, lme4, lmer, glmmTMB, random effects, multilevel, repeated measures, ICC, emmeans, statsmodels MixedLM, hierarchical model

## When to use it

Fits and reports linear and generalized mixed-effects (LMM, GLMM, multilevel, hierarchical, repeated-measures) models with random intercepts and slopes for clustered data (subjects, participants, schools, sites) and continuous, binary, or count outcomes. Checks grouping structure, handles singular fits and convergence, compares fixed effects with ML (not REML), uses Kenward-Roger/Satterthwaite df for Gaussian LMMs (z tests or LRT for GLMMs; z tests in Python), checks lme4/lmerTest versions, and reports variance components, ICC, and contrasts. Use when modeling clustered, nested, crossed, or longitudinal data, or lme4, lmer, lmerTest, glmer, glmmTMB, pymer4, random slope, REML, ICC, singular fit, emmeans, or MixedLM. Not for meta-analysis, bayesian-workflow-stan, statistical-power, unclustered statistical-analysis, or r-tidyverse-analysis.

## Example requests

Ask your agent in plain language, for example:

- *"Reaction times measured daily for 18 subjects over 10 days. Fit a model of reaction on days that accounts for subjects."*
- *"My lmer says boundary (singular) fit. Is the random slope effect zero then?"*
- *"I have only 3 hospitals. Should hospital be a random effect?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill mixed-effects-models

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills mixed-effects-models
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `data-science-and-ml` category with `/plugin install data-science-and-ml@research-agent-skills`.

## Related

- [`bayesian-workflow-stan`](/skills/bayesian-workflow-stan)
- [`causal-inference-panel`](/skills/causal-inference-panel)
- [`meta-analysis`](/skills/meta-analysis)
- [`r-tidyverse-analysis`](/skills/r-tidyverse-analysis)
- [`statistical-analysis`](/skills/statistical-analysis)
- [`statistical-power`](/skills/statistical-power)
- [`pymc`](/skills/pymc)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/mixed-effects-models/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
