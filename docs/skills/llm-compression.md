---
title: "llm-compression — AI agent skill for ml training"
description: "Post-training compression of LLMs so they fit and run on smaller GPUs, using bitsandbytes (8-bit/NF4, QLoRA), GPTQ, AWQ, HQQ quantization or Wanda/SparseGPT…"
keywords: ["quantization", "bitsandbytes", "GPTQ", "AWQ", "HQQ", "pruning", "Wanda", "SparseGPT", "QLoRA", "model compression"]
---

# `llm-compression`

**Category:** [ml-training](/skills#ml-training) · **License:** MIT · **Version:** 1.0

**Tags:** quantization, bitsandbytes, GPTQ, AWQ, HQQ, pruning, Wanda, SparseGPT, QLoRA, model compression

## When to use it

Post-training compression of LLMs so they fit and run on smaller GPUs, using bitsandbytes (8-bit/NF4, QLoRA), GPTQ, AWQ, HQQ quantization or Wanda/SparseGPT pruning. Use when a model does not fit in GPU memory, when choosing a quantization method, quantizing your own checkpoint, or pruning a model, and always with an eval-before/after check. Covers the former quantizing-models-bitsandbytes, gptq, awq-quantization, hqq-quantization and model-pruning skills. Not for GGUF/llama.cpp files (use llama-cpp) or for serving (use llm-serving).

## Example requests

Ask your agent in plain language, for example:

- *"How do I load a 4-bit AWQ Llama 3 8B in transformers?"*
- *"I have a fine-tuned Mistral-7B-Instruct in ./checkpoints/mistral-ft that I want to quantize to 4-bit with activation-aware quantization for vLLM serving on an A100. I'm getting 'CUDA out of memory' during the calibration step on a 24GB card. How should I do this and fix the OOM?"*
- *"I need to fit a 70B chat model onto two 40GB GPUs for inference, with about 3% perplexity increase at most and as fast as possible decoding. Which compression approach should I use and how do I set it up?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill llm-compression

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills llm-compression
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ml-training` category with `/plugin install ml-training@research-agent-skills`.

## Related

- [`evaluating-llms-harness`](/skills/evaluating-llms-harness)
- [`llama-cpp`](/skills/llama-cpp)
- [`llm-serving`](/skills/llm-serving)
- [`llm-finetuning-frontends`](/skills/llm-finetuning-frontends)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/llm-compression/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
