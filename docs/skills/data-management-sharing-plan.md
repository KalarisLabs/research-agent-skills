---
title: "data-management-sharing-plan — AI agent skill for research writing"
description: "Prepares a funder data management and sharing plan (NIH 2026 format page; NSF Research.gov DMSP tool; guidance for other funders) from the project's real data…"
keywords: ["data management plan", "DMS plan", "DMSP", "NIH", "NSF", "data sharing", "repositories"]
---

# `data-management-sharing-plan`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** data management plan, DMS plan, DMSP, NIH, NSF, data sharing, repositories

## When to use it

Prepares a funder data management and sharing plan (NIH 2026 format page; NSF Research.gov DMSP tool; guidance for other funders) from the project's real data inventory, checks it against the recorded element list and word limits, and flags every repository claim for verification. Use when asked to write or check a DMS plan, DMP or DMSP, choose a repository for a grant, or answer "what data must I share". Not for the full proposal (use research-grants), a replication package for a published paper (replication-package) or depositing a dataset (dataset-deposit).

## Example requests

Ask your agent in plain language, for example:

- *"Write the data management and sharing plan for my NIH R01 on mouse RNA-seq."*
- *"Check this DMS plan against the NIH word limits."*
- *"Our NSF proposal needs a DMSP. Should I upload a 2-page PDF?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill data-management-sharing-plan

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills data-management-sharing-plan
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`dataset-deposit`](/skills/dataset-deposit)
- [`deidentification-anonymization`](/skills/deidentification-anonymization)
- [`irb-ethics-application`](/skills/irb-ethics-application)
- [`replication-package`](/skills/replication-package)
- [`research-grants`](/skills/research-grants)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/data-management-sharing-plan/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
