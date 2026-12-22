---
title: "deidentification-anonymization — AI agent skill for clinical and health"
description: "De-identify research data before sharing or analysis - redact direct identifiers from free text (interview transcripts, clinical notes, open survey answers)…"
keywords: ["de-identification", "anonymisation", "PII", "PHI", "HIPAA Safe Harbor", "GDPR", "pseudonymisation", "k-anonymity", "l-diversity", "Presidio", "redaction"]
---

# `deidentification-anonymization`

**Category:** [clinical-and-health](/skills#clinical-and-health) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** de-identification, anonymisation, PII, PHI, HIPAA Safe Harbor, GDPR, pseudonymisation, k-anonymity, l-diversity, Presidio, redaction

## When to use it

De-identify research data before sharing or analysis - redact direct identifiers from free text (interview transcripts, clinical notes, open survey answers) with a reviewable redaction log, check tabular data for k-anonymity and l-diversity, and map the result to HIPAA Safe Harbor (45 CFR 164.514(b)(2)), Expert Determination and GDPR pseudonymisation vs anonymisation. Uses Presidio when installed and a standard-library regex fallback. Use when someone asks to anonymise transcripts, remove PII or PHI, de-identify a dataset for a repository or IRB, check the 18 Safe Harbor identifiers, assess re-identification or linkage risk (for example a voter roll join), or check whether a patient CSV with quasi-identifiers such as age, sex and zip is safe to share at a required k. Not for DICOM pixel/header de-identification (pointer only), consent forms (use irb-ethics-application) or transcription itself (use interview-transcription-diarization).

## Example requests

Ask your agent in plain language, for example:

- *"I have 20 interview transcripts as .txt. Remove names, phone numbers and dates before my co-author sees them. I have a list of participant names."*
- *"Check whether my patient CSV (age, sex, zip, diagnosis) is safe to share. The repository requires k=5."*
- *"Which of the 18 HIPAA Safe Harbor identifiers does my redaction cover?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill deidentification-anonymization

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills deidentification-anonymization
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `clinical-and-health` category with `/plugin install clinical-and-health@research-agent-skills`.

## Related

- [`data-management-sharing-plan`](/skills/data-management-sharing-plan)
- [`dataset-deposit`](/skills/dataset-deposit)
- [`pydicom`](/skills/pydicom)
- [`r-tidyverse-analysis`](/skills/r-tidyverse-analysis)
- [Skills for medicine and clinical research](/fields/medicine)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/deidentification-anonymization/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
