---
title: "experiment-tracking — AI agent skill for ml training"
description: "Log metrics, hyperparameters, artifacts and sweeps for ML training runs with Weights & Biases (wandb), MLflow, TensorBoard or SwanLab."
keywords: ["experiment tracking", "Weights & Biases", "wandb", "MLflow", "TensorBoard", "SwanLab", "sweeps", "artifacts"]
---

# `experiment-tracking`

**Category:** [ml-training](/skills#ml-training) · **License:** MIT · **Version:** 1.0

**Tags:** experiment tracking, Weights & Biases, wandb, MLflow, TensorBoard, SwanLab, sweeps, artifacts

## When to use it

Log metrics, hyperparameters, artifacts and sweeps for ML training runs with Weights & Biases (wandb), MLflow, TensorBoard or SwanLab. Use when instrumenting a training script, comparing runs, running hyperparameter sweeps, versioning model artifacts, or choosing between W&B, MLflow, TensorBoard and SwanLab for a lab. Covers the former weights-and-biases, mlflow, tensorboard and experiment-tracking-swanlab skills. Not for statistical analysis of results (use statistical-power or exploratory-data-analysis) or for pipeline orchestration.

## Example requests

Ask your agent in plain language, for example:

- *"How do I log my loss curves to wandb?"*
- *"I'm fine-tuning bert-base-uncased with HuggingFace Trainer in train_glue.py on a cluster with a flaky network, and my run keeps crashing with 'wandb: ERROR Error communicating with wandb process' and 'CommError: Run initialization has timed out'. I want to keep the metrics and upload them later. How should I set this up?"*
- *"I've trained 40 ResNet variants with different learning rates, batch sizes and weight decays. I want the search over those settings automated so I can see which combination gives the best validation accuracy, and then share a summary with my labmates. What should I do?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill experiment-tracking

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills experiment-tracking
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ml-training` category with `/plugin install ml-training@research-agent-skills`.

## Related

- [`llm-observability`](/skills/llm-observability)
- [`statistical-power`](/skills/statistical-power)
- [`pytorch-lightning`](/skills/pytorch-lightning)
- [`ray-train`](/skills/ray-train)
- [`scikit-learn`](/skills/scikit-learn)
- [`umap-learn`](/skills/umap-learn)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/experiment-tracking/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
