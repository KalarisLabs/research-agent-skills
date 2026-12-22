---
title: "vision-language-models — AI agent skill for multimodal and emerging"
description: "Use pretrained vision-language models in research: CLIP (zero-shot image classification, image-text matching, cross-modal retrieval), BLIP-2 (captioning…"
keywords: ["vision-language", "CLIP", "BLIP-2", "LLaVA", "zero-shot classification", "image captioning", "VQA"]
---

# `vision-language-models`

**Category:** [multimodal-and-emerging](/skills#multimodal-and-emerging) · **License:** MIT · **Version:** 1.0

**Tags:** vision-language, CLIP, BLIP-2, LLaVA, zero-shot classification, image captioning, VQA

## When to use it

Use pretrained vision-language models in research: CLIP (zero-shot image classification, image-text matching, cross-modal retrieval), BLIP-2 (captioning, visual question answering, image-text matching) and LLaVA (visual instruction chat). Use when labelling images without training data, searching images by text, captioning figures or specimens, or asking questions about images, and when choosing between CLIP, BLIP-2 and LLaVA. Covers the former clip, blip-2-vision-language and llava skills. Not for training a task-specific classifier (use pytorch-lightning or transformers), segmentation (use segment-anything-model) or OCR of documents (use document-to-text).

## Example requests

Ask your agent in plain language, for example:

- *"How do I do zero-shot labeling of a folder of photos with CLIP?"*
- *"I have ~40k product photos in /data/catalog/ as JPGs and want a text search box so users can type 'red leather ankle boots' and get the closest images back. I was thinking of ViT-L/14 embeddings stored in FAISS, but my laptop only has 6GB of VRAM and I keep getting CUDA out of memory when I encode in batches of 256. What should I change?"*
- *"We're building a moderation pipeline for user-uploaded images on our research forum. We have no labeled data and no budget to train anything. Can we flag violent or explicit images by comparing the pictures against text descriptions of those categories? How would you set it up and how far can we trust it?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill vision-language-models

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills vision-language-models
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `multimodal-and-emerging` category with `/plugin install multimodal-and-emerging@research-agent-skills`.

## Related

- [`segment-anything-model`](/skills/segment-anything-model)
- [`document-to-text`](/skills/document-to-text)
- [Skills for AI research](/fields/artificial-intelligence)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/vision-language-models/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
