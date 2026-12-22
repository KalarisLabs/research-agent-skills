---
title: "irb-ethics-application — AI agent skill for clinical and health"
description: "Draft the human-subjects ethics (IRB/REC) application and a plain-language informed consent form for a research study, screen which review path is likely…"
keywords: ["IRB", "ethics", "informed consent", "45 CFR 46", "exempt research", "readability", "human subjects", "waiver of consent"]
---

# `irb-ethics-application`

**Category:** [clinical-and-health](/skills#clinical-and-health) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** IRB, ethics, informed consent, 45 CFR 46, exempt research, readability, human subjects, waiver of consent

## When to use it

Draft the human-subjects ethics (IRB/REC) application and a plain-language informed consent form for a research study, screen which review path is likely (exempt candidate, expedited, full board) against 45 CFR 46.104, and check a consent draft for the nine 46.116(b) basic elements, the key-information opener and reading grade level. Use when someone asks for an IRB protocol, ethics application, consent form, information sheet, waiver of consent, exemption check, or readability of a consent form. Not for de-identifying data (use deidentification-anonymization), data management plans (use data-management-sharing-plan), clinical trial registration or reporting checklists (use reporting-guidelines-checker), or non-US/EU law questions beyond pointing to the institution.

## Example requests

Ask your agent in plain language, for example:

- *"Draft an informed consent form for an online survey of 300 undergraduates about sleep habits, 15 minutes, no identifiers collected, gift card."*
- *"Is our interview study of adult nurses (names not recorded, sensitive workplace complaints) exempt from IRB review?"*
- *"Check consent.md for required elements and reading level for an 8th-grade target."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill irb-ethics-application

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills irb-ethics-application
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `clinical-and-health` category with `/plugin install clinical-and-health@research-agent-skills`.

## Related

- [`data-management-sharing-plan`](/skills/data-management-sharing-plan)
- [Skills for medicine and clinical research](/fields/medicine)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/irb-ethics-application/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
