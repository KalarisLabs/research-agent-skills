---
title: "efficient-sequence-architectures — AI agent skill for ml training"
description: "Sub-quadratic sequence models: Mamba selective state-space models (Mamba-1, Mamba-2) and RWKV (RNN/Transformer hybrid, RWKV-7)."
keywords: ["Mamba", "RWKV", "state space models", "linear attention", "long context"]
---

# `efficient-sequence-architectures`

**Category:** [ml-training](/skills#ml-training) · **License:** MIT · **Version:** 1.0

**Tags:** Mamba, RWKV, state space models, linear attention, long context

## When to use it

Sub-quadratic sequence models: Mamba selective state-space models (Mamba-1, Mamba-2) and RWKV (RNN/Transformer hybrid, RWKV-7). Use when you need linear-time or constant-memory sequence modelling, building or loading a Mamba or RWKV language model, long-sequence inference without a KV cache, or comparing them with Transformers. Covers the former mamba-architecture and rwkv-architecture skills. Not for standard Transformer fine-tuning (use llm-finetuning-frontends) or serving (use llm-serving).

## Example requests

Ask your agent in plain language, for example:

- *"How do I install mamba-ssm on my Linux box with an A100?"*
- *"I'm trying to load state-spaces/mamba-1.4b in my script eval_lm.py with AutoModelForCausalLM.from_pretrained and it throws an error about an unrecognized model config. I'm on a 24GB RTX 4090 and want to generate text from a prompt. What should I change?"*
- *"I need to run a language model over 500K-token genomic sequences, and a standard Transformer's KV cache blows up my GPU memory. I want something with linear-time scaling that can also stream. What architecture and setup would you suggest?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill efficient-sequence-architectures

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills efficient-sequence-architectures
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ml-training` category with `/plugin install ml-training@research-agent-skills`.

## Related

- [`llm-finetuning-frontends`](/skills/llm-finetuning-frontends)
- [`llm-serving`](/skills/llm-serving)
- [`optimizing-attention-flash`](/skills/optimizing-attention-flash)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/efficient-sequence-architectures/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
