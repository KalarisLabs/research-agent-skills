---
title: "research-ideation — AI agent skill for ideation and design"
description: "Generate, critique and rank research ideas in structured modes: framework-driven ideation (abstraction ladder, problem reformulation, analogy), evidence-aware…"
keywords: ["research ideation", "brainstorming", "creativity", "idea evaluation", "devil's advocate", "prioritization"]
---

# `research-ideation`

**Category:** [ideation-and-design](/skills#ideation-and-design) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** research ideation, brainstorming, creativity, idea evaluation, devil's advocate, prioritization

## When to use it

Generate, critique and rank research ideas in structured modes: framework-driven ideation (abstraction ladder, problem reformulation, analogy), evidence-aware facilitated brainstorming with scripted scoring, cognitive-science creativity strategies for CS/AI research, and a multi-perspective council or devil's-advocate critique. Use when exploring a new problem space, pivoting a project, prioritizing candidate directions, or stress-testing an idea. Covers the former brainstorming-research-ideas, scientific-brainstorming, creative-thinking-for-research and consciousness-council skills. Not for forming testable hypotheses with predictions (use hypothesis-generation) or checking novelty against literature (use paper-lookup and literature-review).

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
- [`hugging-science`](/skills/hugging-science)
- [`hypothesis-generation`](/skills/hypothesis-generation)
- [`experimental-design`](/skills/experimental-design)
- [`literature-review`](/skills/literature-review)
- [`paper-lookup`](/skills/paper-lookup)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/research-ideation/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
