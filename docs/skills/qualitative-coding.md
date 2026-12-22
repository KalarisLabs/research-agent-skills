---
title: "qualitative-coding — AI agent skill for research writing"
description: "Code qualitative data (interview and focus-group transcripts, open survey answers) with a written codebook, verify that every quoted excerpt really occurs…"
keywords: ["qualitative", "coding", "codebook", "thematic analysis", "intercoder reliability", "Cohen's kappa", "Krippendorff's alpha", "REFI-QDA", "verbatim quotes"]
---

# `qualitative-coding`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** qualitative, coding, codebook, thematic analysis, intercoder reliability, Cohen's kappa, Krippendorff's alpha, REFI-QDA, verbatim quotes

## When to use it

Code qualitative data (interview and focus-group transcripts, open survey answers) with a written codebook, verify that every quoted excerpt really occurs verbatim in the named transcript and speaker, compute intercoder agreement (percent agreement, Cohen's kappa, Krippendorff's alpha), and archive via REFI-QDA. Use when someone asks to code transcripts, build a codebook, do a first-pass coding with an LLM, check quotes, compute kappa or alpha, or prepare findings for NVivo, MAXQDA or ATLAS.ti. Not for producing transcripts (use interview-transcription-diarization), removing identifiers (use deidentification-anonymization), or quantitative text mining and topic models.

## Example requests

Ask your agent in plain language, for example:

- *"Here are 10 de-identified interview transcripts. Draft a codebook for barriers to telehealth and code them, with quotes."*
- *"Check that every quote in codings.csv is actually in the transcripts folder."*
- *"Two of us coded 60 units. Compute kappa and Krippendorff's alpha; our plan says alpha at least 0.70."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill qualitative-coding

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills qualitative-coding
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/qualitative-coding/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
