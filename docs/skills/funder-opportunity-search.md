---
title: "funder-opportunity-search — AI agent skill for research writing"
description: "Finds and shortlists funding opportunities for a research project from public sources (Grants.gov, plus NIH RePORTER and NSF Awards to see what a funder has…"
keywords: ["funding search", "grants.gov", "NIH RePORTER", "NSF awards", "funders"]
---

# `funder-opportunity-search`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** funding search, grants.gov, NIH RePORTER, NSF awards, funders

## When to use it

Finds and shortlists funding opportunities for a research project from public sources (Grants.gov, plus NIH RePORTER and NSF Awards to see what a funder has paid for), logs every search, and refuses to call a deadline or eligibility verified until the call page is read. Use when asked "who funds this", "find a grant for X", "which NIH or NSF programmes fit", or "is this call still open". Not for writing the proposal (use research-grants), fellowships for a person (fellowship-applications), or compute and telescope time (resource-allocation-proposals).

## Example requests

Ask your agent in plain language, for example:

- *"Find US funding opportunities for my work on urban pollinator decline."*
- *"Which NIH institutes actually fund gut microbiome and cancer immunotherapy projects?"*
- *"Is the NSF LTREB solicitation open right now?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill funder-opportunity-search

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills funder-opportunity-search
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`fellowship-applications`](/skills/fellowship-applications)
- [`novelty-prior-art-check`](/skills/novelty-prior-art-check)
- [`research-grants`](/skills/research-grants)
- [`resource-allocation-proposals`](/skills/resource-allocation-proposals)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/funder-opportunity-search/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
