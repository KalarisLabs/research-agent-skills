---
title: "dataset-deposit — AI agent skill for reproducibility and research software"
description: "Prepare a dataset or code archive for deposit in a research repository."
keywords: ["Zenodo", "DataCite", "DOI", "ORCID", "metadata", "FAIR", "data deposit", "research data", "archive", "license"]
---

# `dataset-deposit`

**Category:** [reproducibility-and-research-software](/skills#reproducibility-and-research-software) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** Zenodo, DataCite, DOI, ORCID, metadata, FAIR, data deposit, research data, archive, license

## When to use it

Prepare a dataset or code archive for deposit in a research repository. Validates deposit metadata (title, creators with ORCID check digits, publisher, year, resource type, license), builds DataCite and Zenodo metadata JSON, and dry-runs the upload against the Zenodo sandbox (file checks, secrets scan, size limits, exact requests) without publishing. Use when the user says "deposit my data", "get a DOI", "Zenodo", "DataCite metadata", "archive the code for the paper", "dataset citation", or "make this FAIR". Not for the paper's availability statements (use reproducibility-statement), the replication README and rerun (use replication-package), or de-identifying data (use deidentification-anonymization).

## Example requests

Ask your agent in plain language, for example:

- *"Prepare my survey dataset for deposit on Zenodo. I'm Jane Doe, ORCID 0000-0002-1825-0097, CC-BY-4.0, files in data/."*
- *"Check my ORCID 0000-0002-1825-0098 is right before I deposit."*
- *"Which fields does DataCite require? Give me the current list."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill dataset-deposit

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills dataset-deposit
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `reproducibility-and-research-software` category with `/plugin install reproducibility-and-research-software@research-agent-skills`.

## Related

- [`data-management-sharing-plan`](/skills/data-management-sharing-plan)
- [`deidentification-anonymization`](/skills/deidentification-anonymization)
- [`environment-capture`](/skills/environment-capture)
- [`replication-package`](/skills/replication-package)
- [`reproducibility-statement`](/skills/reproducibility-statement)
- [`plos`](/skills/plos)
- [`protocolsio-integration`](/skills/protocolsio-integration)
- [`resource-allocation-proposals`](/skills/resource-allocation-proposals)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/dataset-deposit/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
