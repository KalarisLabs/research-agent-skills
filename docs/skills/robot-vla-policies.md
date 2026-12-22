---
title: "robot-vla-policies — AI agent skill for multimodal and emerging"
description: "Fine-tune, serve and evaluate vision-language-action robot policies: OpenVLA-OFT (LIBERO and ALOHA), openpi (pi0, pi0-fast, pi0.5 on ALOHA, DROID, LIBERO) and…"
keywords: ["robotics", "VLA", "OpenVLA-OFT", "openpi", "pi0", "Cosmos Policy", "LIBERO", "RoboCasa", "ALOHA"]
---

# `robot-vla-policies`

**Category:** [multimodal-and-emerging](/skills#multimodal-and-emerging) · **License:** MIT · **Version:** 1.0

**Tags:** robotics, VLA, OpenVLA-OFT, openpi, pi0, Cosmos Policy, LIBERO, RoboCasa, ALOHA

## When to use it

Fine-tune, serve and evaluate vision-language-action robot policies: OpenVLA-OFT (LIBERO and ALOHA), openpi (pi0, pi0-fast, pi0.5 on ALOHA, DROID, LIBERO) and NVIDIA Cosmos Policy (LIBERO and RoboCasa evaluation). Use when reproducing a VLA paper result, adapting a policy to a custom robot dataset, converting JAX checkpoints to PyTorch, running headless simulation evaluations, or serving a policy to a robot client. Covers the former fine-tuning-openvla-oft, fine-tuning-serving-openpi and evaluating-cosmos-policy skills. Not for generic RL (use llm-rl-frameworks or stable-baselines3) or classic robot control and simulation (use a simulation skill).

## Example requests

Ask your agent in plain language, for example:

- *"How do I evaluate the pretrained OpenVLA-OFT checkpoint on LIBERO-Goal?"*
- *"I fine-tuned an OFT+ policy on my own ALOHA data with 3 cameras. The server starts fine, but the arms move with the wrong scale and the actions look jittery. I trained with --use_film True --num_images_in_input 3 --image_aug True. The client calls http://gpu-box:8777/act. What should I check?"*
- *"I have a 7B vision-language-action model and about 200 teleoperated demos in RLDS format for a tabletop task. I want to adapt it with low-rank adapters and swap the discrete action-token output for a regression head. How should I set up the training run, and which checkpoints should I evaluate?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill robot-vla-policies

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills robot-vla-policies
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `multimodal-and-emerging` category with `/plugin install multimodal-and-emerging@research-agent-skills`.

## Related

- [`pufferlib`](/skills/pufferlib)
- [`llm-rl-frameworks`](/skills/llm-rl-frameworks)
- [`stable-baselines3`](/skills/stable-baselines3)
- [Skills for AI research](/fields/artificial-intelligence)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/robot-vla-policies/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
