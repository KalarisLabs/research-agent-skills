---
title: "llm-guardrails — AI agent skill for ml evaluation and safety"
description: "Safety classifiers and runtime rails for LLM applications: Meta LlamaGuard (prompt/response safety classification), Prompt Guard (prompt-injection and…"
keywords: ["guardrails", "LlamaGuard", "Prompt Guard", "NeMo Guardrails", "prompt injection", "jailbreak", "content safety"]
---

# `llm-guardrails`

**Category:** [ml-evaluation-and-safety](/skills#ml-evaluation-and-safety) · **License:** MIT · **Version:** 1.0

**Tags:** guardrails, LlamaGuard, Prompt Guard, NeMo Guardrails, prompt injection, jailbreak, content safety

## When to use it

Safety classifiers and runtime rails for LLM applications: Meta LlamaGuard (prompt/response safety classification), Prompt Guard (prompt-injection and jailbreak detection) and NVIDIA NeMo Guardrails (Colang flows, input/output checks). Use when filtering user input or retrieved documents for injection, classifying model responses as safe or unsafe, adding runtime rails to a research chatbot, or choosing between LlamaGuard, Prompt Guard and NeMo Guardrails. Covers the former llamaguard, prompt-guard and nemo-guardrails skills. Not for red-teaming research or alignment training (use fine-tuning-with-trl) or privacy redaction of datasets (use deidentification-anonymization when available).

## Example requests

Ask your agent in plain language, for example:

- *"How do I run LlamaGuard on user prompts before they hit my chatbot?"*
- *"I'm running Meta-Llama-Guard-3-8B through HF Transformers on a T4 in moderate.py and getting CUDA out of memory, plus each call takes ~450ms. I need to serve it to our team as an HTTP moderation endpoint. What should I change?"*
- *"Our assistant sometimes writes replies about drugs or self-harm that we don't want shown to users. I want a self-hosted classifier to check each model reply before display, and it's flagging too many harmless medical-education answers. How should I set this up and cut the false positives?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill llm-guardrails

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills llm-guardrails
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ml-evaluation-and-safety` category with `/plugin install ml-evaluation-and-safety@research-agent-skills`.

## Related

- [`llm-observability`](/skills/llm-observability)
- [`nemo-curator`](/skills/nemo-curator)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/llm-guardrails/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
