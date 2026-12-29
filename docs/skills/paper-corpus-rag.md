---
title: "paper-corpus-rag — AI agent skill for knowledge and rag"
description: "Answer questions over the user's own folder of research papers (PDF or Markdown) with citations to the exact file and page, by converting PDFs to page-marked…"
keywords: ["RAG", "retrieval", "hybrid search", "SQLite FTS5", "BM25", "PDF conversion", "literature synthesis", "citations", "evaluation"]
---

# `paper-corpus-rag`

**Category:** [knowledge-and-rag](/skills#knowledge-and-rag) · **License:** MIT · **Version:** 2.0 · **Includes scripts**

**Tags:** RAG, retrieval, hybrid search, SQLite FTS5, BM25, PDF conversion, literature synthesis, citations, evaluation

## When to use it

Answer questions over the user's own folder of research papers (PDF or Markdown) with citations to the exact file and page, by converting PDFs to page-marked Markdown with a quality grade, indexing them in SQLite (BM25, optional embeddings fused by reciprocal rank), locating papers, reading the full converted files, and checking every citation with a script. Use when a user wants to chat with or search a PDF collection, find which paper says X, synthesize evidence across a corpus, handle scanned PDFs or damaged tables, choose between keyword and hybrid retrieval or decide whether a few thousand papers even need a vector database, run conceptual or semantic queries when keyword search misses differently worded papers, or evaluate a paper-QA pipeline. Not for new literature discovery beyond the user's own files (use paper-lookup), verifying that references exist (use citation-verification), nor for indexing anything other than research papers.

## Example requests

Ask your agent in plain language, for example:

- *"I have 300 PDFs of papers in papers/. Let me ask questions and get answers with citations to the exact page."*
- *"My RAG over our lab's papers gives the right paper but the wrong number from a table."*
- *"Some PDFs are scans and search finds nothing for papers I know are there."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill paper-corpus-rag

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills paper-corpus-rag
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `knowledge-and-rag` category with `/plugin install knowledge-and-rag@research-agent-skills`.

## Related

- [`document-to-text`](/skills/document-to-text)
- [`firecrawl-research-index`](/skills/firecrawl-research-index)
- [`fulltext-acquisition`](/skills/fulltext-acquisition)
- [`llm-app-frameworks`](/skills/llm-app-frameworks)
- [`paper-card`](/skills/paper-card)
- [`citation-verification`](/skills/citation-verification)
- [`literature-review`](/skills/literature-review)
- [`paper-lookup`](/skills/paper-lookup)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/paper-corpus-rag/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
