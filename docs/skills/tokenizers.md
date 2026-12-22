---
title: "tokenizers — AI agent skill for ml training"
description: "Train, load and inspect subword tokenizers (BPE, WordPiece, Unigram) with HuggingFace Tokenizers or SentencePiece."
keywords: ["tokenization", "BPE", "WordPiece", "Unigram", "HuggingFace Tokenizers", "SentencePiece", "vocabulary"]
---

# `tokenizers`

**Category:** [ml-training](/skills#ml-training) · **License:** MIT · **Version:** 1.0

**Tags:** tokenization, BPE, WordPiece, Unigram, HuggingFace Tokenizers, SentencePiece, vocabulary

## When to use it

Train, load and inspect subword tokenizers (BPE, WordPiece, Unigram) with HuggingFace Tokenizers or SentencePiece. Use when building a custom vocabulary for a new corpus or language, converting a tokenizer to transformers PreTrainedTokenizerFast, tracking token-to-character alignment, or training a reproducible multilingual/CJK model with `spm_train`. Covers the former huggingface-tokenizers and sentencepiece skills. Not for LLM fine-tuning itself (use llm-finetuning-frontends or fine-tuning-with-trl) or for counting API tokens for billing.

## Example requests

Ask your agent in plain language, for example:

- *"How do I train a BPE tokenizer on my own text files?"*
- *"I'm fine-tuning a token classification model for biomedical NER on ~/data/pubmed_abstracts.jsonl (about 4 GB). My labels are character spans, and after tokenizing with a custom tokenizer I can't line them up with the tokens. How do I get each token's start/end character positions and assign labels, including handling truncation at 512 tokens with overflowing sequences?"*
- *"I have a corpus of Python source code and legal contracts, and I need a vocabulary of about 32k subword units tailored to it, then I want to plug it into a Hugging Face model using the standard from_pretrained workflow and Trainer. What's the best way to build that?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill tokenizers

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills tokenizers
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `ml-training` category with `/plugin install ml-training@research-agent-skills`.

## Related

- [`fine-tuning-with-trl`](/skills/fine-tuning-with-trl)
- [`llm-finetuning-frontends`](/skills/llm-finetuning-frontends)
- [Skills for machine learning research](/fields/machine-learning)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/tokenizers/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
