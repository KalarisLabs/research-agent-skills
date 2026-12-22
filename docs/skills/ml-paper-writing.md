---
title: "ml-paper-writing — AI agent skill for research writing"
description: "Help authors plan, draft and check machine-learning papers for NeurIPS, ICML, ICLR, ACL/ARR and AAAI."
keywords: ["ML papers", "NeurIPS", "ICML", "ICLR", "ACL", "ARR", "AAAI", "LaTeX", "checklist", "citations", "narrative"]
---

# `ml-paper-writing`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 2.0

**Tags:** ML papers, NeurIPS, ICML, ICLR, ACL, ARR, AAAI, LaTeX, checklist, citations, narrative

## When to use it

Help authors plan, draft and check machine-learning papers for NeurIPS, ICML, ICLR, ACL/ARR and AAAI. Every section is built from the authors' own results and verified citations, with venue limits read from references/facts.yaml and checked against the current call. Use when the user says "NeurIPS paper", "ICML submission", "ICLR paper", "ACL ARR paper", "AAAI paper", "ML paper abstract", "paper checklist", "camera-ready for an ML conference", or "convert my paper to another venue". Not for systems venues; use systems-paper-writing instead. Not for HCI; use hci-paper-writing. Not for position-track opinion pieces; use perspective-and-commentary.

## Example requests

Ask your agent in plain language, for example:

- *"Help me write up my paper for ICLR. I've got the code and results in a folder."*
- *"I have ~/proj/sae-steering with results/ablation_table.csv, wandb exports, and a README. We steer Llama-3-8B with sparse autoencoder features and it beats prompting on 4 benchmarks. Can you draft the abstract and intro for NeurIPS 2025? I need to stay inside 9 pages and fill in the checklist later."*
- *"My related work section has about 30 references that I pulled together with ChatGPT, and I'm worried some are fake. Can you check them and tidy up the section before I submit to ACL?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill ml-paper-writing

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills ml-paper-writing
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`abstract-and-title`](/skills/abstract-and-title)
- [`academic-plotting`](/skills/academic-plotting)
- [`acm-sigconf`](/skills/acm-sigconf)
- [`data-and-software-papers`](/skills/data-and-software-papers)
- [`hci-paper-writing`](/skills/hci-paper-writing)
- [`citation-verification`](/skills/citation-verification)
- [`paper-lookup`](/skills/paper-lookup)
- [`perspective-and-commentary`](/skills/perspective-and-commentary)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/ml-paper-writing/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
