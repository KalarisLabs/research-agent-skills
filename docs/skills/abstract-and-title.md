---
title: "abstract-and-title — AI agent skill for research writing"
description: "Write, cut or convert a paper's abstract (unstructured, or structured with Background/Methods/Results/Conclusions headings), candidate titles, keywords…"
keywords: ["abstract", "title", "keywords", "highlights", "significance statement", "lay summary", "word limit"]
---

# `abstract-and-title`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 2.0 · **Includes scripts**

**Tags:** abstract, title, keywords, highlights, significance statement, lay summary, word limit

## When to use it

Write, cut or convert a paper's abstract (unstructured, or structured with Background/Methods/Results/Conclusions headings), candidate titles, keywords, Elsevier/Cell highlights, a PNAS significance statement or a plain-language lay summary for patients and the public, from the user's own results, within a stated word or character limit and without adding numbers or claims. Use when an abstract is over its word limit, when converting an abstract to structured headings, when choosing between titles, when writing highlights, significance or author-summary text, or when a lay summary is needed. Not for the main text or discussion (use scientific-writing), the journal pitch (use cover-letter-to-editor), or making prose sound less machine-written (use unslop-academic-writing).

## Example requests

Ask your agent in plain language, for example:

- *"Cut my 320-word abstract to 250 words for PLOS ONE and suggest three better titles."*
- *"Turn these results into a 150-word unstructured abstract: retrospective cohort of 8,410 adults, statin use associated with 18% lower dementia hazard (HR 0.82, 95% CI 0.74-0.91), residual confounding possible."*
- *"Write Elsevier highlights for my soil carbon paper: no-till plots stored 0.4 t C/ha/yr more over 12 years across 9 sites; effect absent in sandy soils."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill abstract-and-title

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills abstract-and-title
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`cover-letter-to-editor`](/skills/cover-letter-to-editor)
- [`ml-paper-writing`](/skills/ml-paper-writing)
- [`scientific-slides`](/skills/scientific-slides)
- [`scientific-writing`](/skills/scientific-writing)
- [`unslop-academic-writing`](/skills/unslop-academic-writing)
- [`venue-templates`](/skills/venue-templates)
- [`cell-press`](/skills/cell-press)
- [`data-and-software-papers`](/skills/data-and-software-papers)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/abstract-and-title/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
