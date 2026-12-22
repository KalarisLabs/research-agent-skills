---
title: "llm-serving — AI agent skill for ml inference and ops"
description: "Serve LLMs for high-throughput batch or API inference with vLLM (default), SGLang or TensorRT-LLM."
keywords: ["LLM serving", "vLLM", "SGLang", "TensorRT-LLM", "batch inference", "OpenAI-compatible"]
---

# `llm-serving`

**Category:** [ml-inference-and-ops](/skills#ml-inference-and-ops) · **License:** MIT · **Version:** 1.0

**Tags:** LLM serving, vLLM, SGLang, TensorRT-LLM, batch inference, OpenAI-compatible

## When to use it

Serve LLMs for high-throughput batch or API inference with vLLM (default), SGLang or TensorRT-LLM. Use when deploying a model behind an OpenAI-compatible endpoint, running large offline inference over a dataset, needing structured/constrained JSON output with prefix caching (SGLang), or squeezing latency on NVIDIA GPUs (TensorRT-LLM), including `vllm serve`. Covers the former serving-llms-vllm, sglang and tensorrt-llm skills. Not for CPU or Apple Silicon inference (use llama-cpp), not for schema-valid output from a hosted API (use structured-llm-output), not for fine-tuning.

## Example requests

Ask your agent in plain language, for example:

- *"How do I serve Llama-3-8B with vLLM behind an OpenAI-style API?"*
- *"I'm trying to load Qwen2.5-72B-Instruct-AWQ on 2x A100 80GB for our lab's chat tool and vLLM crashes with 'CUDA out of memory' during model loading. Command: vllm serve Qwen/Qwen2.5-72B-Instruct-AWQ --tensor-parallel-size 2. What should I change?"*
- *"I have 200,000 abstracts in abstracts.jsonl and need to run an open-weights model over all of them to extract structured summaries on one shared GPU server. What's the fastest way to do this without writing a request loop against an API?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill llm-serving

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills llm-serving
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ml-inference-and-ops` category with `/plugin install ml-inference-and-ops@research-agent-skills`.

## Related

- [`efficient-sequence-architectures`](/skills/efficient-sequence-architectures)
- [`llama-cpp`](/skills/llama-cpp)
- [`llm-app-frameworks`](/skills/llm-app-frameworks)
- [`llm-compression`](/skills/llm-compression)
- [`cloud-gpu-orchestration`](/skills/cloud-gpu-orchestration)
- [`structured-llm-output`](/skills/structured-llm-output)
- [`ml-training-recipes`](/skills/ml-training-recipes)
- [`optimizing-attention-flash`](/skills/optimizing-attention-flash)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/llm-serving/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
