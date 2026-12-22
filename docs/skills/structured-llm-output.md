---
title: "structured-llm-output — AI agent skill for llm applications"
description: "Get schema-valid output from LLMs for data extraction and coding with Instructor (Pydantic models and retries over API models), Outlines (grammar-constrained…"
keywords: ["structured output", "JSON schema", "Pydantic", "Instructor", "Outlines", "Guidance", "constrained decoding", "extraction"]
---

# `structured-llm-output`

**Category:** [llm-applications](/skills#llm-applications) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** structured output, JSON schema, Pydantic, Instructor, Outlines, Guidance, constrained decoding, extraction

## When to use it

Get schema-valid output from LLMs for data extraction and coding with Instructor (Pydantic models and retries over API models), Outlines (grammar-constrained decoding for local models) or Guidance (regex, select and grammars). Use when extracting typed fields from papers or text, forcing JSON or regex-matching output, or choosing between Instructor, Outlines and Guidance. Covers the former guidance, outlines and instructor skills. Not for serving models (use llm-serving) or for judging whether extracted values are correct (use a verification step with a human sample).

## Example requests

Ask your agent in plain language, for example:

- *"How do I force a local Llama model to only output a date like 2024-03-15? Regex-constrained decoding please."*
- *"I'm labeling clinical trial abstracts in abstracts.csv into exactly four categories (RCT, cohort, case report, review) using a llama.cpp GGUF model on my workstation. Sometimes the model returns 'Randomized study' or adds explanations and my pandas parsing breaks. How can I make it only ever emit one of the four labels?"*
- *"I want a model to produce SQL-like queries for my lab's sample database, and the output must always parse under a specific grammar, no syntax errors ever. I also want it to first think of the table to use, then fill in the query, in several steps with Python if-statements in between. How should I build this?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill structured-llm-output

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills structured-llm-output
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `llm-applications` category with `/plugin install llm-applications@research-agent-skills`.

## Related

- [`llm-app-frameworks`](/skills/llm-app-frameworks)
- [`llm-serving`](/skills/llm-serving)
- [`document-to-text`](/skills/document-to-text)
- [Skills for AI research](/fields/artificial-intelligence)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/structured-llm-output/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
