---
title: "replication-package — AI agent skill for reproducibility and research software"
description: "Assemble and audit a journal replication package, meaning a README that follows the Social Science Data Editors template (data availability and provenance…"
keywords: ["replication package", "README", "data editor", "reproducibility", "master script", "data availability", "AEA", "social science"]
---

# `replication-package`

**Category:** [reproducibility-and-research-software](/skills#reproducibility-and-research-software) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** replication package, README, data editor, reproducibility, master script, data availability, AEA, social science

## When to use it

Assemble and audit a journal replication package, meaning a README that follows the Social Science Data Editors template (data availability and provenance, dataset list, computational requirements, instructions, list of tables and programs), a single master script, a license, and a clean-copy rerun that compares regenerated outputs with the paper's. rerun_check.py audits the structure and does the rerun. Use when the user says "replication package", "replication archive", "data editor", "AEA data and code", "make my code reproducible for the journal", "README for the replication files", or "will this rerun on a clean machine". Not for the journal's checklist statements (use reproducibility-statement), depositing files to a repository (use dataset-deposit), or capturing hardware and package versions (use environment-capture).

## Example requests

Ask your agent in plain language, for example:

- *"Build the README for my replication package for an economics journal. Code is in code/, data in data/."*
- *"Will my package run on a clean machine? Master script is `python code/main.py`."*
- *"The data editor says my numbers differ from the paper in Table 2. Fix it."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill replication-package

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills replication-package
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `reproducibility-and-research-software` category with `/plugin install reproducibility-and-research-software@research-agent-skills`.

## Related

- [`data-management-sharing-plan`](/skills/data-management-sharing-plan)
- [`dataset-deposit`](/skills/dataset-deposit)
- [`environment-capture`](/skills/environment-capture)
- [`hpc-slurm`](/skills/hpc-slurm)
- [`r-tidyverse-analysis`](/skills/r-tidyverse-analysis)
- [`reproducibility-statement`](/skills/reproducibility-statement)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/replication-package/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
