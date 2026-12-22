---
title: "perspective-and-commentary — AI agent skill for research writing"
description: "Write a perspective, commentary, opinion piece, editorial, correspondence or ML position paper as an argument map in which every factual premise has a…"
keywords: ["perspective", "commentary", "opinion", "viewpoint", "editorial", "correspondence", "position paper", "argument"]
---

# `perspective-and-commentary`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** perspective, commentary, opinion, viewpoint, editorial, correspondence, position paper, argument

## When to use it

Write a perspective, commentary, opinion piece, editorial, correspondence or ML position paper as an argument map in which every factual premise has a verified source, opinions are labelled, and a real counter-argument is answered. Use when the user says "perspective article", "commentary", "opinion piece", "viewpoint", "letter to the editor", "correspondence", "position paper", "NeurIPS position track", or "write a Comment for Nature". Runs argument_map_check.py. Not for reviews of the literature; use scientific-writing (narrative-review) instead. Not for policy briefs for non-academic readers; use policy-brief instead. Not for original findings; use scientific-writing instead.

## Example requests

Ask your agent in plain language, for example:

- *"Help me write a Perspective for a Nature-family journal arguing that preprint review should be standard."*
- *"Draft a 1,200-word Comment opinion piece arguing for research-assessment reform."*
- *"Write a NeurIPS position paper track submission that argues benchmarks should report cost."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill perspective-and-commentary

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills perspective-and-commentary
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`ml-paper-writing`](/skills/ml-paper-writing)
- [`citation-verification`](/skills/citation-verification)
- [`cover-letter-to-editor`](/skills/cover-letter-to-editor)
- [`paper-lookup`](/skills/paper-lookup)
- [`policy-brief`](/skills/policy-brief)
- [`scientific-writing`](/skills/scientific-writing)
- [`unslop-academic-writing`](/skills/unslop-academic-writing)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/perspective-and-commentary/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
