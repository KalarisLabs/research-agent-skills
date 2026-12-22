---
title: "literature-review — AI agent skill for literature review"
description: "Plan, search, synthesise and write a narrative or scoping literature review (a thesis chapter, a review article, a related-work section) with a logged search…"
keywords: ["literature review", "narrative review", "scoping review", "SANRA", "PRISMA-ScR", "search log", "synthesis", "related work"]
---

# `literature-review`

**Category:** [literature-review](/skills#literature-review) · **License:** MIT · **Version:** 2.0 · **Includes scripts**

**Tags:** literature review, narrative review, scoping review, SANRA, PRISMA-ScR, search log, synthesis, related work

## When to use it

Plan, search, synthesise and write a narrative or scoping literature review (a thesis chapter, a review article, a related-work section) with a logged search, verified citations and no invented sources. Use when the user says "literature review", "narrative review", "scoping review", "review the literature on", "related work section", "thesis chapter 2", "map the evidence", "find research gaps", or "SANRA". Runs search_log.py and verify_citations.py. Not for systematic reviews or meta-analyses; use systematic-review-prisma instead. Not for looking up one paper or DOI; use paper-lookup instead. Not for formatting a bibliography; use bibtex-hygiene instead.

## Example requests

Ask your agent in plain language, for example:

- *"I'm writing chapter 2 of my thesis on protein language models for variant effect prediction. I have 40 papers in refs/plm_papers.bib. Draft the literature review section grouped by theme and verify the bibliography."*
- *"Do a scoping literature review for my lab of what is known about microplastics crossing the blood-brain barrier and where the evidence is thin."*
- *"Write the related-work section for my paper on graph neural networks for molecules."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill literature-review

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills literature-review
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `literature-review` category with `/plugin install literature-review@research-agent-skills`.

## Related

- [`autoskill`](/skills/autoskill)
- [`citation-verification`](/skills/citation-verification)
- [`folklore-variant-evidence`](/skills/folklore-variant-evidence)
- [`bibtex-hygiene`](/skills/bibtex-hygiene)
- [`citation-management`](/skills/citation-management)
- [`paper-lookup`](/skills/paper-lookup)
- [`scientific-writing`](/skills/scientific-writing)
- [`systematic-review-prisma`](/skills/systematic-review-prisma)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/literature-review/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
