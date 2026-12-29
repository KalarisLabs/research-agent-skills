---
title: "pyzotero — AI agent skill for literature review"
description: "Reads and writes Zotero libraries from Python with pyzotero 1.13.0 and the Zotero Web API v3: items, collections, tags, attachments, saved searches, full-text…"
keywords: ["Zotero", "reference management", "citations", "BibTeX", "literature"]
---

# `pyzotero`

**Category:** [literature-review](/skills#literature-review) · **License:** MIT · **Version:** 1.2

**Tags:** Zotero, reference management, citations, BibTeX, literature

## When to use it

Reads and writes Zotero libraries from Python with pyzotero 1.13.0 and the Zotero Web API v3: items, collections, tags, attachments, saved searches, full-text content, and BibTeX, CSL-JSON, and bibliography export. Also covers the pyzotero CLI and MCP server for a local Zotero 7. Use when fetching or searching library items programmatically; when creating, updating, or deleting references, collections, or tags; when uploading PDF attachments or downloading files; when exporting citations as BibTeX or CSL-JSON; when building research automation around a Zotero user or group library. Not for formatting citations in a manuscript or verifying references against external databases.

## Example requests

Ask your agent in plain language, for example:

- *"How do I dump every item in my Zotero library to a BibTeX file with Python?"*
- *"I have a group library (zotero.org/groups/4829311/ml-benchmarks) and 40 PDFs in ./papers/ named smith2021.pdf etc. How do I write a Python script that creates a collection called 'Benchmarks 2025', creates a journalArticle item per PDF, and attaches each PDF? Also I keep hitting HTTP 403 on write."*
- *"I want a nightly Python script for my Zotero reading list that finds items tagged 'to-read' added over 30 days ago, puts them into an 'Overdue' collection, and removes 'to-read' from only those items without deleting the tag from newer papers."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill pyzotero

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills pyzotero
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `literature-review` category with `/plugin install literature-review@research-agent-skills`.

## Related

- [`citation-management`](/skills/citation-management)
- [`protocolsio-integration`](/skills/protocolsio-integration)
- [`reference-manager-interop`](/skills/reference-manager-interop)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/pyzotero/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
