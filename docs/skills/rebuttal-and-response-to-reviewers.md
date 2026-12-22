---
title: "rebuttal-and-response-to-reviewers — AI agent skill for research writing"
description: "Answer the criticisms an author received on their own submitted manuscript - point-by-point responses for a journal revise-and-resubmit, conference rebuttals…"
keywords: ["rebuttal", "response to reviewers", "revise and resubmit", "OpenReview", "author response", "appeal"]
---

# `rebuttal-and-response-to-reviewers`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 2.0 · **Includes scripts**

**Tags:** rebuttal, response to reviewers, revise and resubmit, OpenReview, author response, appeal

## When to use it

Answer the criticisms an author received on their own submitted manuscript - point-by-point responses for a journal revise-and-resubmit, conference rebuttals under a character limit (OpenReview, ICLR, NeurIPS, ICML, ACL ARR, CVPR), replies to a meta-review, and appeals after rejection. Use when a decision letter arrives with major or minor revisions, when triaging every comment (R1.1, R2.4 ...), drafting a reply with manuscript locations, deciding which new analyses or experiments to run, disagreeing politely when a reviewer misread the method, resolving conflicting reviewer requests, or handling a request to cite the critic's own work. Not for assessing someone else's manuscript (use peer-review) or the submission pitch to an editor (use cover-letter-to-editor).

## Example requests

Ask your agent in plain language, for example:

- *"We got major revisions with 3 reviewers. Help me write the response letter."*
- *"Reviewer 1 says our n = 38 is too small and we can't collect more data. How do I answer honestly in the revision?"*
- *"NeurIPS author rebuttal on OpenReview: four reviewers, scores 3/4/5/6. Which concerns should I prioritise in the limited space?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill rebuttal-and-response-to-reviewers

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills rebuttal-and-response-to-reviewers
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`acm-sigconf`](/skills/acm-sigconf)
- [`cover-letter-to-editor`](/skills/cover-letter-to-editor)
- [`elsevier-cas`](/skills/elsevier-cas)
- [`hci-paper-writing`](/skills/hci-paper-writing)
- [`ieee-transactions`](/skills/ieee-transactions)
- [`ml-paper-writing`](/skills/ml-paper-writing)
- [`nature-portfolio`](/skills/nature-portfolio)
- [`peer-review`](/skills/peer-review)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/rebuttal-and-response-to-reviewers/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
