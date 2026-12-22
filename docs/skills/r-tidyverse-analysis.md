---
title: "r-tidyverse-analysis — AI agent skill for data science and ml"
description: "Run R analyses non-interactively and reproducibly."
keywords: ["R", "Rscript", "renv", "tidyverse", "dplyr", "tidyr", "modelsummary", "marginaleffects", "gt", "reproducibility"]
---

# `r-tidyverse-analysis`

**Category:** [data-science-and-ml](/skills#data-science-and-ml) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** R, Rscript, renv, tidyverse, dplyr, tidyr, modelsummary, marginaleffects, gt, reproducibility

## When to use it

Run R analyses non-interactively and reproducibly. Detects R/Rscript, bootstraps a project library with renv (renv.lock), runs .R scripts through the run_r.py bridge with a timeout and captures stdout, stderr, exit code and output files as JSON, and gives dplyr/tidyr, modelsummary/gt and marginaleffects idioms that write tables to files. Use when the user wants to run an R script, set up renv, make tidyverse code reproducible, produce regression tables with modelsummary, or when another skill (meta-analysis, mixed-effects-models, bayesian-workflow-stan, causal-inference-panel) needs Rscript. Not for pure Python statistics (use statsmodels or statistical-analysis), Stata, or freezing a whole machine image (use environment-capture).

## Example requests

Ask your agent in plain language, for example:

- *"Can you run my analysis.R script in the project folder and tell me the coefficient on treatment? It reads data/trial.csv."*
- *"Set up renv for this R project so my coauthor gets the same package versions. We use dplyr, tidyr, fixest and modelsummary."*
- *"Write me an R script that fits lm(y ~ treat) and lm(y ~ treat + age + sex) and exports a regression table to Word, plus the average marginal effect of treat."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill r-tidyverse-analysis

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills r-tidyverse-analysis
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `data-science-and-ml` category with `/plugin install data-science-and-ml@research-agent-skills`.

## Related

- [`causal-inference-panel`](/skills/causal-inference-panel)
- [`environment-capture`](/skills/environment-capture)
- [`hpc-slurm`](/skills/hpc-slurm)
- [`meta-analysis`](/skills/meta-analysis)
- [`mixed-effects-models`](/skills/mixed-effects-models)
- [`bayesian-workflow-stan`](/skills/bayesian-workflow-stan)
- [`deidentification-anonymization`](/skills/deidentification-anonymization)
- [`replication-package`](/skills/replication-package)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/r-tidyverse-analysis/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
