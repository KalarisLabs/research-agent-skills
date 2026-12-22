---
title: "statistical-consistency-check — AI agent skill for research writing"
description: "Audits a manuscript's reported statistics for internal consistency - recomputes p-values from t, F, chi-square, z and r results with statcheck-style rounding…"
keywords: ["statcheck", "GRIM", "GRIMMER", "p-values", "reproducibility", "manuscript audit", "numeric consistency"]
---

# `statistical-consistency-check`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** statcheck, GRIM, GRIMMER, p-values, reproducibility, manuscript audit, numeric consistency

## When to use it

Audits a manuscript's reported statistics for internal consistency - recomputes p-values from t, F, chi-square, z and r results with statcheck-style rounding rules, applies GRIM and GRIMMER tests to means and SDs of integer data, and traces every reported number to an analysis output file. Use when the user says check my statistics, statcheck, recompute p-values, GRIM test, GRIMMER, are these numbers consistent, trace numbers to outputs, or reviews a paper for numerical errors. Not for fixing or running the analysis (use statistical-analysis), not for pooling effect sizes (use meta-analysis), not for judging misconduct (report inconsistencies only).

## Example requests

Ask your agent in plain language, for example:

- *"Check whether the statistics in my results section are internally consistent: 't(28) = 2.20, p = .01'."*
- *"Paper reports F(2, 45) = 3.10, p &lt; .05. Is that right?"*
- *"A scale mean of 5.27 with n = 43 on a 7-point item. Is that possible?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill statistical-consistency-check

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills statistical-consistency-check
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`meta-analysis`](/skills/meta-analysis)
- [`statistical-analysis`](/skills/statistical-analysis)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/statistical-consistency-check/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
