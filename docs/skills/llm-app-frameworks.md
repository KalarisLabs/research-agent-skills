---
title: "llm-app-frameworks — AI agent skill for llm applications"
description: "Build LLM pipelines, RAG apps and agents when a research tool needs a framework: LangChain, LlamaIndex or CrewAI."
keywords: ["LangChain", "LlamaIndex", "CrewAI", "RAG", "agents", "LLM applications"]
---

# `llm-app-frameworks`

**Category:** [llm-applications](/skills#llm-applications) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** LangChain, LlamaIndex, CrewAI, RAG, agents, LLM applications

## When to use it

Build LLM pipelines, RAG apps and agents when a research tool needs a framework: LangChain, LlamaIndex or CrewAI. Use when wiring document Q&A, retrieval chains, tool-calling agents or multi-agent crews, or choosing between LangChain, LlamaIndex and CrewAI. Covers the former langchain, llamaindex and crewai-multi-agent skills. Not for a ready-made research retrieval pipeline with citation checks (use paper-corpus-rag), for structured extraction only (use structured-llm-output), or for tracing (use llm-observability).

## Example requests

Ask your agent in plain language, for example:

- *"How do I make a LangChain agent that can call a web search tool?"*
- *"I'm in my lab's repo with 40 PDFs of protocol papers in ./papers. I'm using langchain 0.3 with Chroma and an Anthropic model. When I query, retrieval returns chunks that cut sentences in half and the answers miss context. Can you fix my pipeline so it loads the PDFs, splits them sensibly, and answers questions with sources?"*
- *"I want a chatbot for my group's wiki that remembers what was said earlier in the conversation, and I want to be able to switch between OpenAI and Gemini without rewriting everything. What should I use and how do I set it up?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill llm-app-frameworks

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills llm-app-frameworks
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `llm-applications` category with `/plugin install llm-applications@research-agent-skills`.

## Related

- [`aeon`](/skills/aeon)
- [`document-to-text`](/skills/document-to-text)
- [`llm-serving`](/skills/llm-serving)
- [`paper-corpus-rag`](/skills/paper-corpus-rag)
- [`structured-llm-output`](/skills/structured-llm-output)
- [`open-notebook`](/skills/open-notebook)
- [Skills for AI research](/fields/artificial-intelligence)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/llm-app-frameworks/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
