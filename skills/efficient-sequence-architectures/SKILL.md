---
name: efficient-sequence-architectures
description: 'Sub-quadratic sequence models: Mamba selective state-space models (Mamba-1, Mamba-2) and RWKV (RNN/Transformer hybrid, RWKV-7). Use when you need linear-time or constant-memory sequence modelling, building or loading a Mamba or RWKV language model, long-sequence inference without a KV cache, or comparing them with Transformers. Covers the former mamba-architecture and rwkv-architecture skills. Not for standard Transformer fine-tuning (use llm-finetuning-frontends) or serving (use llm-serving).'
license: MIT
compatibility: NVIDIA GPU with CUDA kernels for Mamba and RWKV training (CPU inference possible for small models); Python 3.10+; pin packages per references/facts.yaml.
metadata:
  version: '1.0'
  category: ml-training
  maintainer: Kalaris Labs
  last-reviewed: '2026-12-22'
  review-interval-days: '180'
  status: active
  tags: Mamba, RWKV, state space models, linear attention, long context
---

# Efficient Sequence Architectures

Two model families. Read the matching reference, run a small test, and compare against a Transformer baseline before claiming efficiency gains.

## When to use / when not
- Your task needs very long sequences or low inference memory, or you are studying SSM/RNN-style models.
- Not for ordinary fine-tuning (`llm-finetuning-frontends`) or serving a standard LLM (`llm-serving`).

## Which tool
| Situation | Model | Read |
|---|---|---|
| Selective SSM, building a Mamba block or `MambaLMHeadModel`, loading pretrained Mamba checkpoints | Mamba | `references/mamba-architecture.md` (+ `mamba-architecture/architecture-details.md`, `training-guide.md`, `benchmarks.md`) |
| RNN-mode inference with no KV cache, RWKV-7, state passing, DeepSpeed fine-tuning | RWKV | `references/rwkv-architecture.md` (+ `rwkv-architecture/rwkv7.md`, `architecture-details.md`, `state-management.md`) |

## Rules
- MUST measure, on the user's hardware and sequence lengths, memory and tokens/s for the model and a Transformer baseline of similar size; report both.
- NEVER cite benchmark tables or "O(n)" speedup claims from the references as results for the user's task.
- MUST state which kernel path is used (CUDA kernels vs fallback), because speed and numerics differ.
- Versions per `references/facts.yaml` (verified 2026-12-22); CUDA kernel builds are fragile, so check the install message. If a lookup fails, write `[UNVERIFIED: reason]` and keep going.

## Procedure
1. Ask: task, sequence length, hardware, train or inference, baseline.
2. Choose the model; read its reference.
3. Install pinned in a fresh venv; confirm `python -c "import <pkg>"` and that CUDA kernels load.
4. Run a forward and generation test on a small checkpoint; record memory and tokens/s.
5. Run the same test for a similar-size Transformer; run the gate.

## Verification gate
Forward pass returns finite logits of expected shape; generation of 50 tokens completes; memory and tokens/s for both models are printed in one table at the same sequence length. Max 2 fix loops (kernel build, dtype), then report.

## Output contract
```
model+package version | kernel path | seq len | memory | tokens/s | Transformer baseline same metrics | notes
Not checked: quality on the user's task
```

## Stop and escalate
| Situation | Action |
|---|---|
| CUDA kernel build fails twice | Report log; offer the fallback path and mark speed `unverified`. |
| User wants a quality claim vs Transformers | Require a task evaluation; do not infer from speed. |

## Worked example
Input: "Is Mamba cheaper than a Transformer for 64k-token inputs on my GPU?" Install, run the memory/throughput table at 64k, report; quality is a separate question.
Unverified case: "Does RWKV match Llama quality?" Answer: not measured here; needs a task eval.

## Known traps
- Mamba-1 and Mamba-2 differ in state size and kernels; do not mix checkpoints and code.
- RNN-mode and parallel-mode RWKV give the same outputs only up to numerical tolerance.

## Related skills
| Skill | Switch when |
|---|---|
| llm-finetuning-frontends | adapting a Transformer LLM |
| llm-serving | serving a Transformer at throughput |
