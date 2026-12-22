---
title: "arxiv-submission — AI agent skill for journal formats"
description: "Prepare a LaTeX paper's source for upload to arXiv and check it with a preflight script before the user submits, covering .bbl/.bib handling, figure formats…"
keywords: ["arXiv", "preprint", "LaTeX", "submission", "open access", "endorsement"]
---

# `arxiv-submission`

**Category:** [journal-formats](/skills#journal-formats) · **License:** MIT · **Version:** 2.0 · **Includes scripts**

**Tags:** arXiv, preprint, LaTeX, submission, open access, endorsement

## When to use it

Prepare a LaTeX paper's source for upload to arXiv and check it with a preflight script before the user submits, covering .bbl/.bib handling, figure formats, case-mismatched paths, private comments and files, hidden files, file size, license choice, endorsement, metadata, versions and replacements. Use when posting a preprint to arXiv, when arXiv's TeX processing fails, before uploading source, or when replacing a version after acceptance. Not for choosing a journal (use journal-selection), venue templates (use venue-templates), cleaning the .bib itself (use bibtex-hygiene), or double-blind venue anonymity rules (check the venue; use cover-letter-to-editor for the pitch).

## Example requests

Ask your agent in plain language, for example:

- *"arXiv failed to compile my paper, help me prepare the source upload. Folder is paper/."*
- *"My LaTeX has \includegraphics\{Fig1\} but the file is fig1.pdf. Works on my Windows laptop, fails on arXiv."*
- *"I use biblatex with biber. What should I upload, .bbl or .bib?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill arxiv-submission

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills arxiv-submission
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `journal-formats` category with `/plugin install journal-formats@research-agent-skills`.

## Related

- [`acm-sigconf`](/skills/acm-sigconf)
- [`bibtex-hygiene`](/skills/bibtex-hygiene)
- [`citation-verification`](/skills/citation-verification)
- [`reproducibility-statement`](/skills/reproducibility-statement)
- [`venue-templates`](/skills/venue-templates)
- [`ieee-transactions`](/skills/ieee-transactions)
- [`springer-lncs`](/skills/springer-lncs)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/arxiv-submission/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
