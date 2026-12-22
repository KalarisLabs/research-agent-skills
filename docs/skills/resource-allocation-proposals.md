---
title: "resource-allocation-proposals — AI agent skill for research writing"
description: "Writes and checks proposals for shared research resources (HPC allocations such as ACCESS, NERSC, INCITE, EuroHPC; telescope time such as ESO, ALMA, HST/JWST…"
keywords: ["HPC allocation", "ACCESS", "telescope proposal", "ESO", "ALMA", "beamtime", "service units"]
---

# `resource-allocation-proposals`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** HPC allocation, ACCESS, telescope proposal, ESO, ALMA, beamtime, service units

## When to use it

Writes and checks proposals for shared research resources (HPC allocations such as ACCESS, NERSC, INCITE, EuroHPC; telescope time such as ESO, ALMA, HST/JWST; synchrotron and neutron beamtime), computing the requested service units or hours from measured benchmark logs or exposure-time-calculator runs and tying every number to evidence. Use when asked for an allocation request, a resource justification, "how many node-hours do I need", an observing proposal or a beamtime proposal. Not for research grants (use research-grants), batch-scheduler setup (use hpc-slurm if installed) or data deposits (use dataset-deposit).

## Example requests

Ask your agent in plain language, for example:

- *"I need an ACCESS allocation for 100 production runs of my CFD code. How many SUs should I ask for?"*
- *"For my HPC allocation proposal, here are my scaling runs on 128 and 256 cores and the charge factor from the policy page. Compute the service units request."*
- *"Which ACCESS project type should I choose for a 10-page proposal?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill resource-allocation-proposals

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills resource-allocation-proposals
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`funder-opportunity-search`](/skills/funder-opportunity-search)
- [`research-grants`](/skills/research-grants)
- [`citation-verification`](/skills/citation-verification)
- [`dataset-deposit`](/skills/dataset-deposit)
- [`hpc-slurm`](/skills/hpc-slurm)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/resource-allocation-proposals/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
