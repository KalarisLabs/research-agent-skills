---
title: "reporting-guidelines-checker — AI agent skill for clinical and health"
description: "Check a manuscript or protocol against the right reporting guideline (CONSORT 2025, SPIRIT 2025, STROBE, PRISMA 2020, ARRIVE 2.0, TRIPOD+AI, STARD 2015, CARE…"
keywords: ["reporting guidelines", "CONSORT", "SPIRIT", "STROBE", "PRISMA", "ARRIVE", "TRIPOD", "STARD", "CARE", "COREQ", "SRQR", "EQUATOR", "checklist"]
---

# `reporting-guidelines-checker`

**Category:** [clinical-and-health](/skills#clinical-and-health) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** reporting guidelines, CONSORT, SPIRIT, STROBE, PRISMA, ARRIVE, TRIPOD, STARD, CARE, COREQ, SRQR, EQUATOR, checklist

## When to use it

Check a manuscript or protocol against the right reporting guideline (CONSORT 2025, SPIRIT 2025, STROBE, PRISMA 2020, ARRIVE 2.0, TRIPOD+AI, STARD 2015, CARE, COREQ, SRQR) by selecting the guideline, building an item-by-location table from the user's official checklist, and verifying every claimed location against the manuscript text. Use when someone asks which reporting guideline applies, to fill in or audit a CONSORT/PRISMA/STROBE/ARRIVE checklist, what is missing before journal submission, or for the version history of a guideline. Not for risk-of-bias tools (use systematic-review), trial registration (use clinical-trial-registration), or general manuscript editing (use scientific-writing).

## Example requests

Ask your agent in plain language, for example:

- *"Which reporting guideline should I use for my randomised trial of a tutoring program, and is it the latest version?"*
- *"Fill in the CONSORT checklist for paper.md and tell me which items are missing."*
- *"Audit my PRISMA 2020 checklist mapping for my meta-analysis against the manuscript."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill reporting-guidelines-checker

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills reporting-guidelines-checker
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `clinical-and-health` category with `/plugin install clinical-and-health@research-agent-skills`.

## Related

- [`plos`](/skills/plos)
- [Skills for medicine and clinical research](/fields/medicine)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/reporting-guidelines-checker/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
