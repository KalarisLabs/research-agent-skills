---
title: "llm-rl-frameworks — AI agent skill for ml training"
description: "Pick and run a multi-GPU or multi-node RL post-training framework for LLMs: verl, OpenRLHF, slime, miles or torchforge."
keywords: ["reinforcement learning", "RLHF", "GRPO", "PPO", "verl", "OpenRLHF", "slime", "miles", "torchforge"]
---

# `llm-rl-frameworks`

**Category:** [ml-training](/skills#ml-training) · **License:** MIT · **Version:** 1.0

**Tags:** reinforcement learning, RLHF, GRPO, PPO, verl, OpenRLHF, slime, miles, torchforge

## When to use it

Pick and run a multi-GPU or multi-node RL post-training framework for LLMs: verl, OpenRLHF, slime, miles or torchforge. Use when single-node TRL is not enough and you need PPO, GRPO, RLOO or agentic RL with Ray, vLLM, SGLang, Megatron or TorchTitan backends, or when comparing these frameworks. Covers the former verl-rl-training, openrlhf-training, slime-rl-training, miles-rl-training and torchforge-rl-training skills. Not for single-node SFT, DPO, GRPO or SimPO (use fine-tuning-with-trl) or for config-driven SFT (use llm-finetuning-frontends).

## Example requests

Ask your agent in plain language, for example:

- *"How do I turn on FP8 rollout and training for a Qwen3-MoE run so RL doesn't collapse?"*
- *"I'm running GRPO on DeepSeek-V3 with miles on 4 nodes of H200. After about 200 steps the reward drops sharply and the logprobs from SGLang don't match Megatron's. Is this a train-inference mismatch, and how do I fix it? My args currently include --use-tis --tis-threshold 0.9 but I don't use any routing replay."*
- *"My RL rollouts are the bottleneck when post-training a big MoE model. Generation takes far longer than the gradient update. I'd like to speed up sampling by having a small helper model propose tokens that the main model checks, and the helper should stay in sync with the policy as it changes. What setup do I need?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill llm-rl-frameworks

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills llm-rl-frameworks
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ml-training` category with `/plugin install ml-training@research-agent-skills`.

## Related

- [`fine-tuning-with-trl`](/skills/fine-tuning-with-trl)
- [`llm-finetuning-frontends`](/skills/llm-finetuning-frontends)
- [`nnsight-remote-interpretability`](/skills/nnsight-remote-interpretability)
- [`robot-vla-policies`](/skills/robot-vla-policies)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/llm-rl-frameworks/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
