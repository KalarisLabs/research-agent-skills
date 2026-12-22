---
title: "environment-capture — AI agent skill for reproducibility and research software"
description: "Record the computational environment of a research project (OS, CPU, RAM, GPU/driver/CUDA, Python and packages, tool versions, git commit, lockfiles) into a…"
keywords: ["reproducibility", "environment", "lockfile", "uv", "renv", "docker", "CUDA", "GPU", "hardware", "provenance"]
---

# `environment-capture`

**Category:** [reproducibility-and-research-software](/skills#reproducibility-and-research-software) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** reproducibility, environment, lockfile, uv, renv, docker, CUDA, GPU, hardware, provenance

## When to use it

Record the computational environment of a research project (OS, CPU, RAM, GPU/driver/CUDA, Python and packages, tool versions, git commit, lockfiles) into a JSON record plus a Markdown table, and check that the project environment is actually pinned (uv.lock, requirements ==, renv.lock, Docker digests, flake.lock). Use when the user says "record my environment", "what hardware did I run this on", "pin my dependencies", "make this reproducible", asks for the compute or software section of a methods or README, or runs capture_env.py or check_lockfiles.py. Not for running R code (use r-tidyverse-analysis), cluster job scripts (use hpc-slurm), or the full journal replication archive (use replication-package).

## Example requests

Ask your agent in plain language, for example:

- *"Record the exact hardware and software I used for my experiments so I can paste it into the methods section."*
- *"Check my repo for unpinned dependencies before I tag the release. It has a requirements.txt with pandas>=2.0 and a Dockerfile starting FROM python:latest."*
- *"Our model trained on a GPU, but I forgot which CUDA version. Can you tell me?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill environment-capture

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills environment-capture
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `reproducibility-and-research-software` category with `/plugin install reproducibility-and-research-software@research-agent-skills`.

## Related

- [`dataset-deposit`](/skills/dataset-deposit)
- [`hpc-slurm`](/skills/hpc-slurm)
- [`r-tidyverse-analysis`](/skills/r-tidyverse-analysis)
- [`replication-package`](/skills/replication-package)
- [`reproducibility-statement`](/skills/reproducibility-statement)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/environment-capture/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
