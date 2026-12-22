---
title: "document-to-text — AI agent skill for literature review"
description: "Convert PDFs, Word, PowerPoint, Excel, HTML and scans into text or Markdown for reading, RAG and extraction."
keywords: ["PDF parsing", "OCR", "Markdown conversion", "bounding boxes", "RAG ingestion", "LiteParse", "MarkItDown"]
---

# `document-to-text`

**Category:** [literature-review](/skills#literature-review) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** PDF parsing, OCR, Markdown conversion, bounding boxes, RAG ingestion, LiteParse, MarkItDown

## When to use it

Convert PDFs, Word, PowerPoint, Excel, HTML and scans into text or Markdown for reading, RAG and extraction. Use when you need per-token bounding boxes, layout-preserved text or OCR (LiteParse, `lit parse`) or clean structure-preserving Markdown with provenance for a literature folder (MarkItDown, `markitdown`, markitdown-mcp). Covers the former liteparse and markitdown skills. Not for building a vector index (use paper-corpus-rag) or for editing, merging or filling PDFs (use pdf).

## Example requests

Ask your agent in plain language, for example:

- *"How do I get word-level bounding boxes out of a PDF locally? No cloud APIs please."*
- *"I have a folder of ~300 scanned supplementary PDFs in ./supp_pdfs/ from a proteomics project. Some are image-only scans and OCR is crawling. I need layout-preserved JSON for each, written to ./parsed/, and only pages 5-12 of each since that's where the methods are. What should I run, and how do I speed it up?"*
- *"I'm building a RAG system over my lab's papers, and I want to highlight the exact region of the page where an answer came from, and also show a vision model the page image alongside it. How should I set up the ingestion?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill document-to-text

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills document-to-text
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `literature-review` category with `/plugin install literature-review@research-agent-skills`.

## Related

- [`paper-corpus-rag`](/skills/paper-corpus-rag)
- [`llm-app-frameworks`](/skills/llm-app-frameworks)
- [`structured-llm-output`](/skills/structured-llm-output)
- [`vision-language-models`](/skills/vision-language-models)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/document-to-text/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
