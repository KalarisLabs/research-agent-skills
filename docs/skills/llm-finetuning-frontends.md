---
title: "llm-finetuning-frontends — AI agent skill for ml training"
description: "Config-driven LLM fine-tuning front-ends: Unsloth (fast low-memory LoRA/QLoRA), Axolotl (YAML configs, DPO/KTO/ORPO/GRPO, multi-GPU), LLaMA-Factory (WebUI and…"
keywords: ["fine-tuning", "LoRA", "QLoRA", "Unsloth", "Axolotl", "LLaMA-Factory", "LitGPT"]
---

# `llm-finetuning-frontends`

**Category:** [ml-training](/skills#ml-training) · **License:** MIT · **Version:** 1.0

**Tags:** fine-tuning, LoRA, QLoRA, Unsloth, Axolotl, LLaMA-Factory, LitGPT

## When to use it

Config-driven LLM fine-tuning front-ends: Unsloth (fast low-memory LoRA/QLoRA), Axolotl (YAML configs, DPO/KTO/ORPO/GRPO, multi-GPU), LLaMA-Factory (WebUI and CLI, 100+ models) and LitGPT (clean single-file implementations). Use when setting up a LoRA or QLoRA fine-tune of an open-weight model, choosing between Unsloth, Axolotl, LLaMA-Factory and LitGPT, or debugging such a run. Covers the former axolotl, llama-factory, unsloth and implementing-llms-litgpt skills. Not for TRL-based trainers (use fine-tuning-with-trl), large RL (use llm-rl-frameworks) or pretraining (use llm-pretraining-at-scale).

## Example requests

Ask your agent in plain language, for example:

- *"my axolotl run dies with OOM on 2x A100 40GB when I turn on 8k context. how do I split sequences across the two GPUs?"*
- *"I'm fine-tuning Llama-3.1-8B with QLoRA in Axolotl on a JSONL file of \{"prompt", "chosen", "rejected"\} rows at data/prefs.jsonl. Can you write me a config for DPO and tell me which dataset type to set? I get 'KeyError: messages' right now."*
- *"I trained a model and want to ship a smaller checkpoint to serve with vLLM, and maybe quantize it further later with llmcompressor. How can I save it so the files take less disk space while still loading in those tools?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill llm-finetuning-frontends

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills llm-finetuning-frontends
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ml-training` category with `/plugin install ml-training@research-agent-skills`.

## Related

- [`efficient-sequence-architectures`](/skills/efficient-sequence-architectures)
- [`fine-tuning-with-trl`](/skills/fine-tuning-with-trl)
- [`llm-compression`](/skills/llm-compression)
- [`llm-pretraining-at-scale`](/skills/llm-pretraining-at-scale)
- [`llm-rl-frameworks`](/skills/llm-rl-frameworks)
- [`ml-training-recipes`](/skills/ml-training-recipes)
- [`peft-fine-tuning`](/skills/peft-fine-tuning)
- [`sparse-autoencoder-training`](/skills/sparse-autoencoder-training)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/llm-finetuning-frontends/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
