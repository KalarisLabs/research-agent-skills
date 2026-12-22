---
title: "hpc-slurm — AI agent skill for reproducibility and research software"
description: "Write, validate and debug Slurm batch jobs for research computing."
keywords: ["slurm", "sbatch", "sacct", "HPC", "cluster", "GPU", "array job", "job accounting", "reproducibility"]
---

# `hpc-slurm`

**Category:** [reproducibility-and-research-software](/skills#reproducibility-and-research-software) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** slurm, sbatch, sacct, HPC, cluster, GPU, array job, job accounting, reproducibility

## When to use it

Write, validate and debug Slurm batch jobs for research computing. make_sbatch.py generates an sbatch script and checks it against the partition limits the user supplies; parse_sacct.py turns sacct output into a failure and efficiency report (TIMEOUT, OUT_OF_MEMORY, memory and time actually used). Use when the user says "sbatch", "slurm", "submit to the cluster", "array job", "my job was killed", "sacct", "squeue", "how much memory did it use", or needs GPU or long-running jobs on a university HPC. Not for recording hardware and package versions (use environment-capture), cloud GPU rental (use modal), or running R locally (use r-tidyverse-analysis).

## Example requests

Ask your agent in plain language, for example:

- *"Write an sbatch script to run `python train.py --seed 1` on partition gpu for 12 hours with 8 CPUs, 32G and one A100. I'll paste the partition limits."*
- *"Make an array job that runs 200 seeds, 10 at a time."*
- *"My job died. Here is the sacct output. Why?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill hpc-slurm

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills hpc-slurm
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `reproducibility-and-research-software` category with `/plugin install reproducibility-and-research-software@research-agent-skills`.

## Related

- [`environment-capture`](/skills/environment-capture)
- [`r-tidyverse-analysis`](/skills/r-tidyverse-analysis)
- [`replication-package`](/skills/replication-package)
- [`resource-allocation-proposals`](/skills/resource-allocation-proposals)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/hpc-slurm/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
