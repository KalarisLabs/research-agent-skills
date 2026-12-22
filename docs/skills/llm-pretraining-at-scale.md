---
title: "llm-pretraining-at-scale — AI agent skill for ml training"
description: "Large-scale LLM pretraining with Megatron-Core (tensor, pipeline, sequence, context and expert parallelism, FP8, MoE) or torchtitan (PyTorch-native 4D…"
keywords: ["pretraining", "Megatron-Core", "torchtitan", "4D parallelism", "FSDP2", "FP8", "MoE"]
---

# `llm-pretraining-at-scale`

**Category:** [ml-training](/skills#ml-training) · **License:** MIT · **Version:** 1.0

**Tags:** pretraining, Megatron-Core, torchtitan, 4D parallelism, FSDP2, FP8, MoE

## When to use it

Large-scale LLM pretraining with Megatron-Core (tensor, pipeline, sequence, context and expert parallelism, FP8, MoE) or torchtitan (PyTorch-native 4D parallelism with FSDP2, TP, PP, CP, Float8, distributed checkpointing). Use when planning or launching multi-node pretraining, choosing TP/PP/DP/CP sizes, or choosing between Megatron-Core and torchtitan. Covers the former training-llms-megatron and distributed-llm-pretraining-torchtitan skills. Not for fine-tuning (use llm-finetuning-frontends or fine-tuning-with-trl) or single-node scaling libraries (use deepspeed, fsdp2 or accelerate).

## Example requests

Ask your agent in plain language, for example:

- *"How should I split TP/PP/DP for a 70B LLaMA on 64 H100s with Megatron?"*
- *"I'm pretraining a 13B GPT on 2 nodes of 8xA100-80GB with Megatron-LM, using pretrain_gpt.py and torchrun. At micro-batch 4 with TP=2, PP=1, I get 'CUDA out of memory' in the first forward pass. MFU was around 28% on a smaller test. What should I change, and in what order?"*
- *"We want to train a Mixtral-style 8x7B sparse model from scratch on a 64-GPU H100 cluster and keep the experts spread across devices so it fits. Our loss also spikes after a few thousand steps. How do we set it up?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill llm-pretraining-at-scale

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills llm-pretraining-at-scale
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ml-training` category with `/plugin install ml-training@research-agent-skills`.

## Related

- [`deepspeed`](/skills/deepspeed)
- [`llm-finetuning-frontends`](/skills/llm-finetuning-frontends)
- [`pytorch-fsdp2`](/skills/pytorch-fsdp2)
- [`waypoint-bio`](/skills/waypoint-bio)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/llm-pretraining-at-scale/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
