---
title: "bayesian-workflow-stan — AI agent skill for data science and ml"
description: "Runs a disciplined Bayesian workflow with Stan (CmdStanPy or brms/cmdstanr) - prior predictive checks, a fitting run, a hard diagnostics gate (divergences…"
keywords: ["stan", "cmdstanpy", "brms", "bayesian", "NUTS", "divergences", "R-hat", "ESS", "LOO", "prior predictive"]
---

# `bayesian-workflow-stan`

**Category:** [data-science-and-ml](/skills#data-science-and-ml) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** stan, cmdstanpy, brms, bayesian, NUTS, divergences, R-hat, ESS, LOO, prior predictive

## When to use it

Runs a disciplined Bayesian workflow with Stan (CmdStanPy or brms/cmdstanr) - prior predictive checks, a fitting run, a hard diagnostics gate (divergences, treedepth, E-BFMI, rank-normalised R-hat, bulk and tail ESS), posterior predictive checks, and LOO model comparison - and reports posteriors honestly. Use when the user says Stan, CmdStanPy, cmdstanr, brms, NUTS, divergent transitions, R-hat, ESS, prior predictive, posterior predictive, LOO, ArviZ, or hierarchical Bayesian model. Not for frequentist mixed models (use mixed-effects-models), not for PyMC-based modelling (use pymc), not for summary-statistic pooling without priors (use meta-analysis).

## Example requests

Ask your agent in plain language, for example:

- *"My Stan fit had 37 divergent transitions but R-hat is 1.00 everywhere. Can I report the posterior?"*
- *"Set up a hierarchical model for test scores in 40 schools with CmdStanPy and tell me when it is trustworthy."*
- *"What R-hat and ESS thresholds should I use?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill bayesian-workflow-stan

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills bayesian-workflow-stan
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `data-science-and-ml` category with `/plugin install data-science-and-ml@research-agent-skills`.

## Related

- [`experimental-design`](/skills/experimental-design)
- [`mixed-effects-models`](/skills/mixed-effects-models)
- [`statistical-power`](/skills/statistical-power)
- [`pymc`](/skills/pymc)
- [`r-tidyverse-analysis`](/skills/r-tidyverse-analysis)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/bayesian-workflow-stan/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
