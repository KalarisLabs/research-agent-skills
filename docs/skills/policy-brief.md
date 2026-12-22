---
title: "policy-brief — AI agent skill for research writing"
description: "Turn research evidence into a policy brief, white paper summary, executive summary or technical report for non-academic readers (policymakers, funders…"
keywords: ["policy brief", "white paper", "executive summary", "briefing", "evidence summary", "plain language", "technical report"]
---

# `policy-brief`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** policy brief, white paper, executive summary, briefing, evidence summary, plain language, technical report

## When to use it

Turn research evidence into a policy brief, white paper summary, executive summary or technical report for non-academic readers (policymakers, funders, industry), choosing impartial or advocacy mode and checking sources, plain language and length with brief_check.py. Use when the user says "policy brief", "white paper", "executive summary for decision-makers", "briefing note", "POSTnote style", "technical report for the ministry", "evidence summary for policymakers", or "key messages". Not for journal opinion pieces; use perspective-and-commentary instead. Not for lay-audience press releases or blog posts. Not for grant proposals; use research-grants instead.

## Example requests

Ask your agent in plain language, for example:

- *"Turn my heat-health paper into a two-page policy brief for the city council."*
- *"Write an impartial evidence briefing on e-scooter safety, POSTnote style."*
- *"Write the executive summary for our white paper on grid storage."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill policy-brief

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills policy-brief
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`perspective-and-commentary`](/skills/perspective-and-commentary)
- [`abstract-and-title`](/skills/abstract-and-title)
- [`citation-verification`](/skills/citation-verification)
- [`research-grants`](/skills/research-grants)
- [`scientific-writing`](/skills/scientific-writing)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/policy-brief/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
