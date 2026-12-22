---
title: "citation-verification — AI agent skill for literature review"
description: "Verify that every reference in a manuscript really exists and matches its metadata, catching hallucinated, corrupted, mismatched or retracted citations before…"
keywords: ["citations", "hallucination", "DOI", "Crossref", "DataCite", "OpenAlex", "arXiv", "retraction", "references", "research integrity"]
---

# `citation-verification`

**Category:** [literature-review](/skills#literature-review) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** citations, hallucination, DOI, Crossref, DataCite, OpenAlex, arXiv, retraction, references, research integrity

## When to use it

Verify that every reference in a manuscript really exists and matches its metadata, catching hallucinated, corrupted, mismatched or retracted citations before submission. Use when checking a .bib file or reference list, after an AI assistant drafted citations, when a DOI may point to the wrong paper, when a paper may have been retracted, when a dataset or software DOI (Zenodo, DataCite) will not resolve, when adding missing DOIs, marking unverifiable references, checking whether one DOI is real, or before camera-ready. Also resolves PubMed IDs and arXiv IDs and writes a pass/fail gate file other skills can require. Queries Crossref, DataCite, OpenAlex, PubMed and arXiv and flags Retraction Watch notices; zero dependencies. Not for formatting a .bib (use bibtex-hygiene) or finding new papers (use paper-lookup).

## Example requests

Ask your agent in plain language, for example:

- *"ChatGPT wrote my references. Check that every entry in references.bib actually exists."*
- *"One of my citations might have been retracted. How do I check all 60?"*
- *"The DOI in my bib resolves, but I'm not sure it is the right paper."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill citation-verification

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills citation-verification
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `literature-review` category with `/plugin install literature-review@research-agent-skills`.

## Related

- [`apa7`](/skills/apa7)
- [`arxiv-submission`](/skills/arxiv-submission)
- [`bibtex-hygiene`](/skills/bibtex-hygiene)
- [`citation-management`](/skills/citation-management)
- [`literature-review`](/skills/literature-review)
- [`data-and-software-papers`](/skills/data-and-software-papers)
- [`fellowship-applications`](/skills/fellowship-applications)
- [`firecrawl-research-index`](/skills/firecrawl-research-index)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/citation-verification/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
