---
title: "hci-paper-writing — AI agent skill for research writing"
description: "Plan and check a human-computer interaction paper for CHI, CSCW, UIST or similar ACM venues."
keywords: ["HCI", "CHI", "CSCW", "UIST", "user study", "qualitative", "positionality", "anonymization", "contribution type"]
---

# `hci-paper-writing`

**Category:** [research-writing](/skills#research-writing) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** HCI, CHI, CSCW, UIST, user study, qualitative, positionality, anonymization, contribution type

## When to use it

Plan and check a human-computer interaction paper for CHI, CSCW, UIST or similar ACM venues. It fixes the contribution type, the length class, participant and ethics reporting, positionality for qualitative work and anonymization, then runs hci_check.py. Use when the user says "CHI paper", "CSCW", "UIST", "HCI paper", "user study paper", "ACM sigconf HCI", "contribution type", "positionality statement", or "anonymize my CHI submission". Not for ACM LaTeX template mechanics; use acm-sigconf instead. Not for ML or systems conference papers; use ml-paper-writing or systems-paper-writing instead.

## Example requests

Ask your agent in plain language, for example:

- *"Plan my CHI paper on an interview study with 14 nurses."*
- *"How long can a CHI paper be this year?"*
- *"Check my draft for CHI anonymization problems."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill hci-paper-writing

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills hci-paper-writing
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`acm-sigconf`](/skills/acm-sigconf)
- [`ml-paper-writing`](/skills/ml-paper-writing)
- [`peer-review`](/skills/peer-review)
- [`rebuttal-and-response-to-reviewers`](/skills/rebuttal-and-response-to-reviewers)
- [`scientific-writing`](/skills/scientific-writing)
- [`systems-paper-writing`](/skills/systems-paper-writing)
- [Write a research paper with AI](/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/hci-paper-writing/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
