---
title: "research-ideation — AI agent skill for ideation and design"
description: "Brainstorm and choose research directions when you are stuck, at the beginning of a project, or unsure which question to pursue."
keywords: ["research ideation", "brainstorming", "creativity", "idea evaluation", "devil's advocate", "prioritization"]
---

# `research-ideation`

**Category:** [ideation-and-design](/skills#ideation-and-design) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** research ideation, brainstorming, creativity, idea evaluation, devil's advocate, prioritization

## When to use it

Brainstorm and choose research directions when you are stuck, at the beginning of a project, or unsure which question to pursue. Generate fresh ideas and angles, borrow approaches from other fields, question assumptions and trade-offs everyone takes for granted, run a structured brainstorming session with your lab or team, compare and rank candidate projects on how doable and how important they are, and challenge a decision by arguing it from several expert viewpoints with a devil's advocate. Use when exploring a new problem, pivoting after disappointing results, running out of original ideas, preparing a group discussion or retreat, or deciding between competing options. Not for writing specific hypotheses (use hypothesis-generation), checking whether an idea is novel or already published (use novelty-prior-art-check or literature-review), or designing an experiment.

## Example requests

Ask your agent in plain language, for example:

- *"I'm a second-year PhD student and I have no idea what to work on next. Help me find a good research direction?"*
- *"My group has spent a year on sparse-autoencoder feature steering for Llama-3 8B and our last three experiments on the steering-eval repo all gave marginal gains. I'm thinking of pivoting, but I'm not sure whether to go more general, narrower, or move to another field entirely. Can you help me work out where to take this?"*
- *"Everyone in my subfield says you must pick between model accuracy and privacy when training on hospital records. I want to figure out whether that trade-off is real and whether there's a paper in it. How should I think about it?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill research-ideation

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills research-ideation
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ideation-and-design` category with `/plugin install ideation-and-design@research-agent-skills`.

## Related

- [`arbor`](/skills/arbor)
- [`autoresearch`](/skills/autoresearch)
- [`hypothesis-generation`](/skills/hypothesis-generation)
- [`experimental-design`](/skills/experimental-design)
- [`literature-review`](/skills/literature-review)
- [`paper-lookup`](/skills/paper-lookup)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/research-ideation/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
