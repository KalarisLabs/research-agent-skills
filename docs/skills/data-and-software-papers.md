---
title: "data-and-software-papers — AI agent skill for research writing"
description: "Write a data descriptor (Scientific Data style) or a software paper (JOSS style) so that every file name, checksum, version and claim of use comes from the…"
keywords: ["JOSS", "data descriptor", "Scientific Data", "software paper", "dataset", "FAIR", "paper.md", "Zenodo", "research software"]
---

# `data-and-software-papers`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** JOSS, data descriptor, Scientific Data, software paper, dataset, FAIR, paper.md, Zenodo, research software

## When to use it

Write a data descriptor (Scientific Data style) or a software paper (JOSS style) so that every file name, checksum, version and claim of use comes from the repository or dataset, not from memory. Use when the user says "JOSS paper", "paper.md for my package", "data descriptor", "Scientific Data", "Data in Brief", "describe my dataset", "Data Records section", or "software paper for SoftwareX or JORS". Runs joss_check.py and inventory_from_repo.py. Not for research articles that use a dataset or tool; use scientific-writing instead. Not for the README or API docs; not for citation checking; use citation-verification instead.

## Example requests

Ask your agent in plain language, for example:

- *"Write a JOSS paper for my Python package in ./mypkg."*
- *"How long can a JOSS paper be and which sections are required?"*
- *"Check paper.md against JOSS requirements."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill data-and-software-papers

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills data-and-software-papers
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`abstract-and-title`](/skills/abstract-and-title)
- [`citation-verification`](/skills/citation-verification)
- [`ml-paper-writing`](/skills/ml-paper-writing)
- [`reproducibility-statement`](/skills/reproducibility-statement)
- [`scientific-writing`](/skills/scientific-writing)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/data-and-software-papers/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
