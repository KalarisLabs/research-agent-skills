---
title: "elsevier-cas — AI agent skill for journal formats"
description: "Prepare submissions to Elsevier journals (including The Lancet family style notes, Cell-independent Elsevier titles, and thousands of society journals) using…"
keywords: ["Elsevier", "elsarticle", "CAS template", "highlights", "graphical abstract", "CRediT", "journal formatting"]
---

# `elsevier-cas`

**Category:** [journal-formats](/skills#journal-formats) · **License:** MIT · **Version:** 1.0

**Tags:** Elsevier, elsarticle, CAS template, highlights, graphical abstract, CRediT, journal formatting

## When to use it

Prepare submissions to Elsevier journals (including The Lancet family style notes, Cell-independent Elsevier titles, and thousands of society journals) using the elsarticle LaTeX class, the CAS single/double-column templates or Word, covering highlights, graphical abstracts, keywords, CRediT author statements, declarations of interest, generative-AI disclosure, data availability, reference styles per journal, Editorial Manager submission and "Your Paper Your Way" format-free first submission. Use when targeting an Elsevier journal or fixing elsarticle/CAS template issues.

## Example requests

Ask your agent in plain language, for example:

- *"Prepare my manuscript for an Elsevier journal using the CAS double-column template with highlights and a CRediT statement."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill elsevier-cas

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills elsevier-cas
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `journal-formats` category with `/plugin install journal-formats@research-agent-skills`.

## Related

- [`abstract-and-title`](/skills/abstract-and-title)
- [`bibtex-hygiene`](/skills/bibtex-hygiene)
- [`cover-letter-to-editor`](/skills/cover-letter-to-editor)
- [`rebuttal-and-response-to-reviewers`](/skills/rebuttal-and-response-to-reviewers)
- [`reproducibility-statement`](/skills/reproducibility-statement)
- [`venue-templates`](/skills/venue-templates)
- [`plos`](/skills/plos)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/elsevier-cas/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
