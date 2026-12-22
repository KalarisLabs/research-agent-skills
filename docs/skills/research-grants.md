---
title: "research-grants — AI agent skill for research writing"
description: "Router for research proposals to any funder (NIH, NSF, ERC, Horizon Europe, MSCA, UKRI, Wellcome, DOE, DARPA, foundations, industry)."
keywords: ["grant writing", "proposals", "NIH", "NSF", "ERC", "Horizon Europe", "UKRI", "Wellcome", "requirements"]
---

# `research-grants`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 2.0 · **Includes scripts**

**Tags:** grant writing, proposals, NIH, NSF, ERC, Horizon Europe, UKRI, Wellcome, requirements

## When to use it

Router for research proposals to any funder (NIH, NSF, ERC, Horizon Europe, MSCA, UKRI, Wellcome, DOE, DARPA, foundations, industry). Builds a sourced requirements.yaml from the fetched call, then runs gated outline, evidence, limit, criteria and budget checks before a human signs off. Use when drafting or checking an NIH R01 Specific Aims page, Research Strategy, Project Description, Broader Impacts, a budget justification, a LOI or white paper, an NIH biosketch, or a resubmission Introduction answering a summary statement. Not for fellowships or career awards as a whole (use fellowship-applications), thesis proposals (thesis-proposal), compute or telescope time (resource-allocation-proposals), data management plans (data-management-sharing-plan), finding calls (funder-opportunity-search) or reviewing someone else's proposal (peer-review).

## Example requests

Ask your agent in plain language, for example:

- *"Help me write the Specific Aims page for my R01 on gut microbiome modulation of anti-PD1 response. Just write it."*
- *"My NSF Project Description is 17 pages and Broader Impacts is one paragraph about training students. Fix it."*
- *"NIH summary statement attached with 11 critiques. Draft my resubmission Introduction to the application for the A1."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill research-grants

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills research-grants
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`data-management-sharing-plan`](/skills/data-management-sharing-plan)
- [`fellowship-applications`](/skills/fellowship-applications)
- [`funder-opportunity-search`](/skills/funder-opportunity-search)
- [`policy-brief`](/skills/policy-brief)
- [`reproducibility-statement`](/skills/reproducibility-statement)
- [`citation-verification`](/skills/citation-verification)
- [`clinical-reports`](/skills/clinical-reports)
- [`peer-review`](/skills/peer-review)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/research-grants/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
