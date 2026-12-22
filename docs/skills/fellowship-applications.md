---
title: "fellowship-applications — AI agent skill for research writing"
description: "Helps a student or early-career researcher prepare fellowship and career-award applications (NIH F and K awards, NSF GRFP, MSCA Postdoctoral Fellowships…"
keywords: ["fellowship", "GRFP", "NIH F31", "K99", "MSCA", "personal statement", "career development"]
---

# `fellowship-applications`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** fellowship, GRFP, NIH F31, K99, MSCA, personal statement, career development

## When to use it

Helps a student or early-career researcher prepare fellowship and career-award applications (NIH F and K awards, NSF GRFP, MSCA Postdoctoral Fellowships, HFSP, EMBO, Humboldt, Wellcome early-career schemes) in assist mode. It checks eligibility windows from the quoted call, structures the candidate's goals, training plan, mentor alignment and research plan, and critiques the applicant's own text. Use when asked about a fellowship, GRFP, K99, F31, MSCA-PF or personal statement. Not for lab grants (use research-grants), a thesis prospectus (thesis-proposal), or locating calls (funder-opportunity-search).

## Example requests

Ask your agent in plain language, for example:

- *"I'm applying to MSCA Postdoctoral Fellowships; my PhD was awarded 2019-06-20 and the deadline is next March. Am I eligible?"*
- *"Help me with my NIH F31 Candidate's Goals section."*
- *"Write my GRFP personal statement about my first lab experience."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill fellowship-applications

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills fellowship-applications
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`citation-verification`](/skills/citation-verification)
- [`funder-opportunity-search`](/skills/funder-opportunity-search)
- [`research-grants`](/skills/research-grants)
- [`thesis-proposal`](/skills/thesis-proposal)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/fellowship-applications/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
