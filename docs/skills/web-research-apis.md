---
title: "web-research-apis — AI agent skill for literature review"
description: "Paid web search and extraction APIs for research: Exa (semantic search, research-paper category, URL content extraction) and Parallel (`parallel-cli` search…"
keywords: ["web search", "Exa", "Parallel", "deep research", "URL extraction", "data enrichment"]
---

# `web-research-apis`

**Category:** [literature-review](/skills#literature-review) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** web search, Exa, Parallel, deep research, URL extraction, data enrichment

## When to use it

Paid web search and extraction APIs for research: Exa (semantic search, research-paper category, URL content extraction) and Parallel (`parallel-cli` search, URL/PDF extraction, deep research reports, data enrichment, FindAll entity discovery, monitors). Use when you want current web information beyond built-in search, structured extraction from URLs or PDFs, or a sourced deep-research report. Find recent papers and published findings using academic sources and arXiv preprints. Extract text from accessible PDF links and journal pages, or enrich table rows with web data. Covers the former exa-search and parallel-web skills. Not for finding scholarly papers by DOI/title (use paper-lookup), full-text paper acquisition (use fulltext-acquisition), writing a review (use literature-review), searches of Paperclip’s indexed sources (use paperclip), or page scraping. For the hosted paper index, use firecrawl-research-index.

## Example requests

Ask your agent in plain language, for example:

- *"find recent papers on diffusion models for protein design"*
- *"I'm writing the related-work section for my ICLR submission on sparse autoencoders for interpreting LLM activations. Find me peer-reviewed or arXiv sources from 2024 onward, and skip blog posts and news coverage. Show which search parameters you used."*
- *"Here are 12 links to PDFs and journal pages from our lab's reading list. I need the full text of each pulled into one place so I can skim them for methods details."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill web-research-apis

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills web-research-apis
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `literature-review` category with `/plugin install literature-review@research-agent-skills`.

## Related

- [`open-notebook`](/skills/open-notebook)
- [`paperclip`](/skills/paperclip)
- [`research-lookup`](/skills/research-lookup)
- [`fulltext-acquisition`](/skills/fulltext-acquisition)
- [`paper-lookup`](/skills/paper-lookup)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/web-research-apis/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
