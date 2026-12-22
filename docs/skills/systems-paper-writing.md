---
title: "systems-paper-writing — AI agent skill for research writing"
description: "Plan, draft and check a systems paper (OSDI, SOSP, NSDI, ASPLOS, EuroSys) with page budgets per section, paragraph-level blueprints, writing patterns, an…"
keywords: ["systems papers", "OSDI", "SOSP", "NSDI", "ASPLOS", "EuroSys", "page budget", "evaluation", "blueprint", "LaTeX"]
---

# `systems-paper-writing`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 2.0

**Tags:** systems papers, OSDI, SOSP, NSDI, ASPLOS, EuroSys, page budget, evaluation, blueprint, LaTeX

## When to use it

Plan, draft and check a systems paper (OSDI, SOSP, NSDI, ASPLOS, EuroSys) with page budgets per section, paragraph-level blueprints, writing patterns, an evaluation structure and a pre-submission checklist, using only the authors' own measurements and venue limits read from references/facts.yaml. Use when the user says "OSDI paper", "SOSP paper", "NSDI submission", "ASPLOS paper", "EuroSys", "systems paper intro", "design section", "evaluation section for a systems paper", "page budget", or "systems reviewers". Not for ML venues; use ml-paper-writing instead. Not for HCI; use hci-paper-writing. Not for citation checking; use citation-verification.

## Example requests

Ask your agent in plain language, for example:

- *"How should I split pages across sections for an OSDI submission?"*
- *"I'm drafting the intro for our NSDI paper on a GPU cluster scheduler (intro.tex). Existing schedulers like Gandiva and Tiresias miss a few things for our workloads. Can you lay out the paragraphs so the gaps get stated clearly and tie to our design sections? We plan to list 4 contributions at the end."*
- *"My systems paper draft is done and I want to know how a PC member will judge it. What will they look for, and what should I fix before I hit submit?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill systems-paper-writing

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills systems-paper-writing
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`hci-paper-writing`](/skills/hci-paper-writing)
- [`ml-paper-writing`](/skills/ml-paper-writing)
- [`scientific-writing`](/skills/scientific-writing)
- [`citation-verification`](/skills/citation-verification)
- [`rebuttal-and-response-to-reviewers`](/skills/rebuttal-and-response-to-reviewers)
- [`venue-templates`](/skills/venue-templates)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/systems-paper-writing/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
