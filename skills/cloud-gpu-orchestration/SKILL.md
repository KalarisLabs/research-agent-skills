---
name: cloud-gpu-orchestration
description: 'Rent and orchestrate GPUs for research jobs: Lambda Labs on-demand and reserved instances, or SkyPilot multi-cloud launches with spot recovery and cost control. Use when you need a GPU machine for training or inference, want to run a job across clouds, use spot instances with automatic recovery, or compare where to run. Covers the former lambda-labs-gpu-cloud and skypilot-multi-cloud-orchestration skills. Not for serverless functions (use modal), university clusters with Slurm (use hpc-slurm when available), or the training code itself.'
license: MIT
compatibility: Needs cloud accounts and API keys (Lambda Labs and/or the clouds SkyPilot targets); network; SkyPilot CLI needs Python 3.10+; every launch costs money.
metadata:
  version: '1.0'
  category: ml-inference-and-ops
  maintainer: Kalaris Labs
  last-reviewed: '2026-12-22'
  review-interval-days: '90'
  status: active
  tags: GPU cloud, Lambda Labs, SkyPilot, spot instances, multi-cloud, cost control
---

# Cloud GPU Orchestration

Every command here can spend money. Estimate, confirm, launch small, and tear down.

## When to use / when not
- You need a GPU you do not have, for hours or days, and want the cheapest suitable option.
- Not for serverless (`modal`), not for institutional Slurm clusters, not for the model code.

## Which tool
| Situation | Tool | Read |
|---|---|---|
| One dedicated GPU or cluster with SSH, persistent filesystem, simple setup | Lambda Labs | `references/lambda-labs-gpu-cloud.md` (+ `lambda-labs-gpu-cloud/python-api.md`, `advanced-usage.md`, `troubleshooting.md`) |
| Run the same job on any cloud, spot instances with auto-recovery, managed jobs, serving | SkyPilot | `references/skypilot-multi-cloud-orchestration.md` (+ `skypilot-multi-cloud-orchestration/advanced-usage.md`, `sky-serve-model-serving.md`, `troubleshooting.md`) |

## Intake

| Input | Why | If missing |
|---|---|---|
| GPU type, count and memory | Decides the instance or SkyPilot resources | Ask |
| Duration and upper cost bound | Approval before any launch | Stop and ask; never launch without a bound |
| Data location and sensitivity | Data leaves the machine | Ask; default to no sensitive data |
| Spot acceptable? | Spot instances can be preempted | Ask; default to on-demand |

## Rules
- MUST get explicit user approval of: GPU type and count, expected hours, and an upper cost bound BEFORE any launch. Prices in the references are `unverified`; take current prices from the provider's page or `sky show-gpus` (verify with `sky --help`).
- MUST NOT put API keys in files, commands shown to the user, or logs; read them from environment variables the user has set.
- MUST set an auto-stop or teardown step, and list running instances at the end. NEVER leave instances running.
- Check the SkyPilot version in `references/facts.yaml` (verified 2026-12-22) against the installed one; commands in the references may differ. If a lookup fails, write `[UNVERIFIED: reason]` and keep going.

## Verify first

| Fact | Where to check | How | facts.yaml key |
|---|---|---|---|
| Current GPU price and availability | the provider's page or CLI | `sky show-gpus` (SkyPilot) or the provider API | - |
| skypilot: latest | https://pypi.org/pypi/skypilot/json | re-open the source; recorded value `0.15.0 (2026-12-16)` (verified 2026-12-22) | `cloudgpu.skypilot.latest` |

## Procedure
1. Ask: GPU requirement (memory, count), duration, budget, data location and sensitivity, spot acceptable?
2. Choose the tool; read the reference.
3. Dry run: for SkyPilot, `sky check` and a plan or `sky launch --help`; for Lambda, list instance types via the reference's API call with a read-only key. Show the estimate to the user.
4. After approval, launch the smallest configuration that runs a 5-minute smoke test.
5. Run the real job; copy results off the machine.
6. Tear down and run the gate.

## Verification gate
Final command lists running resources (`sky status` for SkyPilot; the instance list call for Lambda) and shows none from this job; results exist locally (`ls` the output path). Max 2 fix loops for failed launches, then report.

## Output contract
```
tool+version | resources launched (type, count, region) | hours used | estimated vs actual cost (from provider billing, else "not available") | results path | resources still running: none/listed
Not checked: provider SLA, data-residency compliance
```

## Stop and escalate
| Situation | Action |
|---|---|
| No cost approval | Do not launch. |
| Data subject to residency, patient or participant restrictions | Stop; ask; check institutional policy first. |
| Capacity unavailable | Report; offer another GPU/region/provider; do not auto-switch to costlier options. |
| Instances left running after failure | Tear down first, then diagnose. |

## Worked example
Input: "Fine-tune on 1 A100 for ~6 hours, cheapest." SkyPilot with spot allowed: show estimate from `sky show-gpus`, user approves cap, launch smoke test, run, copy outputs, `sky down`, `sky status` shows none.
Unverified case: "Is Lambda cheaper than AWS today?" Answer: prices change; compare current price pages; report `unverified` until checked.

## Known traps
- Spot jobs can be preempted; checkpoint to persistent storage.
- Egress and storage can cost more than expected; include them in the estimate.

## Related skills
| Skill | Switch when |
|---|---|
| modal | serverless functions suit the job better than a VM |
| llm-serving | the job is serving a model |
| environment-capture | you need to record the environment used for the run |
