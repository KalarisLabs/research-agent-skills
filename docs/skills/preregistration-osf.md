---
title: "preregistration-osf — AI agent skill for ideation and design"
description: "Prepare an OSF preregistration (hypotheses, sampling and stopping rule, exclusions, variables, analysis plan), fetch an existing OSF registration read-only…"
keywords: ["preregistration", "OSF", "registered report", "deviations", "open science", "confirmatory", "secondary data"]
---

# `preregistration-osf`

**Category:** [ideation-and-design](/skills#ideation-and-design) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** preregistration, OSF, registered report, deviations, open science, confirmatory, secondary data

## When to use it

Prepare an OSF preregistration (hypotheses, sampling and stopping rule, exclusions, variables, analysis plan), fetch an existing OSF registration read-only through the OSF API, and compare the registered plan against the final manuscript to list every deviation and check the registration preceded data collection. Use when someone asks to preregister a study, pick an OSF template, write a registered report Stage 1 plan, find or read a registration (osf.io id), or report deviations from a preregistration. Not for clinical trial registries (use clinical-trial-registration), power calculations (use statistical-power), or the study design itself (use experimental-design).

## Example requests

Ask your agent in plain language, for example:

- *"Help me preregister my online experiment on OSF: 2 conditions, N=200, alpha .05, data collection starts 2027-02-01."*
- *"Read OSF registration w7a45 and tell me the sampling plan."*
- *"Compare registered.json to my manuscript methods in final.md and list deviations. Data collection began 2026-03-01."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill preregistration-osf

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills preregistration-osf
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ideation-and-design` category with `/plugin install ideation-and-design@research-agent-skills`.

## Related

- [`paperclip`](/skills/paperclip)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/preregistration-osf/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
