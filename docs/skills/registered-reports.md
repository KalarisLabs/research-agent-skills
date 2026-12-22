---
title: "registered-reports — AI agent skill for research writing"
description: "Prepare a Registered Report protocol or results paper with a checked study design table linking question, hypothesis, sampling plan, analysis plan…"
keywords: ["registered report", "Stage 1", "Stage 2", "preregistration", "PCI RR", "design table", "in-principle acceptance", "power analysis"]
---

# `registered-reports`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** registered report, Stage 1, Stage 2, preregistration, PCI RR, design table, in-principle acceptance, power analysis

## When to use it

Prepare a Registered Report protocol or results paper with a checked study design table linking question, hypothesis, sampling plan, analysis plan, interpretation and falsifiable theory. Use when the user says "registered report", "in-principle acceptance", "IPA", "PCI RR", "design table", "study design template", or wants a journal-reviewed preregistration. Also covers the sample size, effect size and power justification for the registered report sampling plan and estimation-only studies with no hypotheses, where you must fill the design table. Runs check_design_table.py. Not for a plain OSF or AsPredicted preregistration with no journal review; use hypothesis-generation instead. Not for results already collected before submission; use scientific-writing instead.

## Example requests

Ask your agent in plain language, for example:

- *"I need to write a Stage 1 registered report for a memory experiment. Where do I start?"*
- *"Check my design table design.csv before I submit to PCI RR."*
- *"My hypothesis is 'X affects Y'. Is that fine for a registered report?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill registered-reports

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills registered-reports
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`experimental-design`](/skills/experimental-design)
- [`hypothesis-generation`](/skills/hypothesis-generation)
- [`rebuttal-and-response-to-reviewers`](/skills/rebuttal-and-response-to-reviewers)
- [`reproducibility-statement`](/skills/reproducibility-statement)
- [`scientific-writing`](/skills/scientific-writing)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/registered-reports/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
