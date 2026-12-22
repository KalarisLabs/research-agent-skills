---
title: "novelty-prior-art-check — AI agent skill for ideation and design"
description: "Answer \"has this been done before?\" for a research idea by searching papers (OpenAlex, Semantic Scholar, arXiv), funded grants (NIH RePORTER, NSF awards…"
keywords: ["novelty", "prior art", "related work", "patents", "grants", "clinical trials", "OpenAlex", "Semantic Scholar", "NIH RePORTER", "CORDIS"]
---

# `novelty-prior-art-check`

**Category:** [ideation-and-design](/skills#ideation-and-design) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** novelty, prior art, related work, patents, grants, clinical trials, OpenAlex, Semantic Scholar, NIH RePORTER, CORDIS

## When to use it

Answer "has this been done before?" for a research idea by searching papers (OpenAlex, Semantic Scholar, arXiv), funded grants (NIH RePORTER, NSF awards, CORDIS), trial registries (ClinicalTrials.gov) and patents (Lens.org, Google Patents), then naming the closest prior work with resolved identifiers, an overlap matrix (problem, method, data, claim) and a verdict with confidence. Use when someone asks whether an idea is novel, wants a prior-art or novelty check before a grant, thesis chapter or paper, asks "is anyone already doing X", or needs the closest related work. Not for a full systematic review (use systematic-review-prisma), plain paper search (use paper-lookup) or checking a reference list (use citation-verification).

## Example requests

Ask your agent in plain language, for example:

- *"I want to use graph neural networks on predicted structures to forecast melting-temperature changes for enzyme mutants. Has this been done?"*
- *"Before I submit my R01, check whether NIH or NSF already funded a project on CRISPR base editing in zebrafish cardiac regeneration."*
- *"Is there already a registered trial of psilocybin combined with rTMS for treatment-resistant depression?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill novelty-prior-art-check

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills novelty-prior-art-check
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ideation-and-design` category with `/plugin install ideation-and-design@research-agent-skills`.

## Related

- [`funder-opportunity-search`](/skills/funder-opportunity-search)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/novelty-prior-art-check/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
