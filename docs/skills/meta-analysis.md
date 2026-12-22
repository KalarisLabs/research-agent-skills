---
title: "meta-analysis — AI agent skill for data science and ml"
description: "Pools study results into a random-effects meta-analysis with REML, heterogeneity (Q, I2, tau2, prediction interval), meta-regression on moderators…"
keywords: ["meta-analysis", "metafor", "random effects", "REML", "heterogeneity", "forest plot", "Egger", "publication bias", "effect size"]
---

# `meta-analysis`

**Category:** [data-science-and-ml](/skills#data-science-and-ml) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** meta-analysis, metafor, random effects, REML, heterogeneity, forest plot, Egger, publication bias, effect size

## When to use it

Pools study results into a random-effects meta-analysis with REML, heterogeneity (Q, I2, tau2, prediction interval), meta-regression on moderators, three-level models for dependent effects, and small-study/publication-bias checks (funnel plot, Egger, PET-PEESE, RoBMA pointer), with forest and funnel plots. Converts reported statistics into effect sizes (Hedges' g from means/SDs, t or F; log OR; log RR; Fisher z; d-logOR-r conversions). Use when the user says meta-analysis, pooled effect, forest plot, I2, heterogeneity, metafor, escalc, rma, Egger test, or has an extraction sheet of study results. Not for searching or screening studies (use systematic-review-prisma), not for single-study power (use statistical-power), not for checking reported p-values (use statistical-consistency-check).

## Example requests

Ask your agent in plain language, for example:

- *"I have 14 trials with means, SDs and n per arm. Pool them into a random-effects meta-analysis and give me I2."*
- *"Here is my extraction sheet with 2x2 counts for 13 BCG trials. Give me the pooled risk ratio and a forest plot."*
- *"Some papers only report t statistics and df. Can I still use them in the meta-analysis?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill meta-analysis

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills meta-analysis
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `data-science-and-ml` category with `/plugin install data-science-and-ml@research-agent-skills`.

## Related

- [`mixed-effects-models`](/skills/mixed-effects-models)
- [`r-tidyverse-analysis`](/skills/r-tidyverse-analysis)
- [`statistical-consistency-check`](/skills/statistical-consistency-check)
- [`statistical-power`](/skills/statistical-power)
- [`systematic-review-prisma`](/skills/systematic-review-prisma)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/meta-analysis/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
