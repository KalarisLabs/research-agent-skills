---
title: "reference-manager-interop — AI agent skill for literature review"
description: "Convert a reference library between BibTeX/BibLaTeX (.bib), RIS (.ris) and CSL-JSON (.json) and check that nothing was lost, with a round-trip checker."
keywords: ["Zotero", "Mendeley", "EndNote", "JabRef", "BibTeX", "RIS", "CSL-JSON", "Pandoc", "Quarto", "Overleaf", "reference manager"]
---

# `reference-manager-interop`

**Category:** [literature-review](/skills#literature-review) · **License:** MIT · **Version:** 2.0 · **Includes scripts**

**Tags:** Zotero, Mendeley, EndNote, JabRef, BibTeX, RIS, CSL-JSON, Pandoc, Quarto, Overleaf, reference manager

## When to use it

Convert a reference library between BibTeX/BibLaTeX (.bib), RIS (.ris) and CSL-JSON (.json) and check that nothing was lost, with a round-trip checker. Use when moving a library between Zotero, Mendeley, EndNote, JabRef, Paperpile or Overleaf, when a RIS/BibTeX export must become a .bib or CSL-JSON file, when setting up an auto-updating .bib from Zotero, or when rendering citations with a CSL style in Pandoc or Quarto. Not for checking that citations are real or correct (use citation-verification), cleaning a .bib file (use bibtex-hygiene), or Zotero API scripting (use pyzotero).

## Example requests

Ask your agent in plain language, for example:

- *"Convert my Mendeley RIS export (mendeley.ris) to BibTeX for Overleaf."*
- *"Turn my references.bib into CSL-JSON for Quarto and make sure nothing was lost."*
- *"Set up my Zotero collection to keep a .bib next to my LaTeX manuscript updated automatically."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill reference-manager-interop

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills reference-manager-interop
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `literature-review` category with `/plugin install literature-review@research-agent-skills`.

## Related

- [`apa7`](/skills/apa7)
- [`bibtex-hygiene`](/skills/bibtex-hygiene)
- [`fulltext-acquisition`](/skills/fulltext-acquisition)
- [`pyzotero`](/skills/pyzotero)
- [`citation-management`](/skills/citation-management)
- [`citation-verification`](/skills/citation-verification)
- [`research-knowledge-graph`](/skills/research-knowledge-graph)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/reference-manager-interop/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
