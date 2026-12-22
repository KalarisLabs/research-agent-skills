---
title: "cloud-gpu-orchestration — AI agent skill for ml inference and ops"
description: "Rent and orchestrate GPUs for research jobs: Lambda Labs on-demand and reserved instances, or SkyPilot multi-cloud launches with spot recovery and cost…"
keywords: ["GPU cloud", "Lambda Labs", "SkyPilot", "spot instances", "multi-cloud", "cost control"]
---

# `cloud-gpu-orchestration`

**Category:** [ml-inference-and-ops](/skills#ml-inference-and-ops) · **License:** MIT · **Version:** 1.0

**Tags:** GPU cloud, Lambda Labs, SkyPilot, spot instances, multi-cloud, cost control

## When to use it

Rent and orchestrate GPUs for research jobs: Lambda Labs on-demand and reserved instances, or SkyPilot multi-cloud launches with spot recovery and cost control. Use when you need a GPU machine for training or inference, want to run a job across clouds, use spot instances with automatic recovery, or compare where to run. Covers the former lambda-labs-gpu-cloud and skypilot-multi-cloud-orchestration skills. Not for serverless functions (use modal), university clusters with Slurm (use hpc-slurm when available), or the training code itself.

## Example requests

Ask your agent in plain language, for example:

- *"How do I attach a persistent filesystem to a Lambda instance? I launched one yesterday and can't see it."*
- *"I'm fine-tuning Llama-3 70B with FSDP using train.py and need a box with 8x H100 and SSH access for about 3 days. My checkpoints are ~140GB each and I don't want to lose them if I terminate. Walk me through launching it with curl against the Lambda API and getting my dataset onto it."*
- *"I need to train across 128 GPUs with fast interconnect for a pretraining run. What are my options for a managed Slurm cluster with InfiniBand?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill cloud-gpu-orchestration

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills cloud-gpu-orchestration
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ml-inference-and-ops` category with `/plugin install ml-inference-and-ops@research-agent-skills`.

## Related

- [`llm-serving`](/skills/llm-serving)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/cloud-gpu-orchestration/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
