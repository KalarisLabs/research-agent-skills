# Benchmarks and skill quality

A skill only helps if it is **well written**, **selected** for the right requests, and
**improves the outcome** when used. We measure all three, plus dedicated benchmarks for
skills whose correctness can be checked mechanically.

| Tier | Question | Tool | Cost | Runs |
|---|---|---|---|---|
| 1. Static quality | Is the skill written to a professional standard? | `tools/skill_quality.py` | free | every PR (gate: no skill below its baseline; new skills ≥ 80) |
| 2. Trigger routing | Is the right skill picked for a request, and not for near misses? | `tools/trigger_bench.py` | free (BM25) / paid (Claude router) | reviewed evals on every PR (gate: hit@3 ≥ 0.9, false-trigger ≤ 0.15) |
| 3. Task outcomes | Are answers better with the skill than without? | `benchmarks/task_evals/run.py` | paid | manual (`benchmarks.yml` dispatch) |
| Domain | Does the skill's tool do its job? | `benchmarks/citation_verification/`, `benchmarks/slop/` | network / paid | weekly / manual |

## Current results

Results are committed in [`results/`](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/results). Model-based numbers are **pilots**: small samples and a
small model, so treat them as indicative. Rerun with larger models and samples before quoting them.

### Charts

Drawn from the committed results. CI fails if a chart drifts from its data.

<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/benchmarks/task-outcomes-dark.svg" /><img src="https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/benchmarks/task-outcomes-light.svg" alt="Dumbbell chart: judge score per task with and without the skill. The skill wins 21 of 23 tasks, mean 7.4 versus 4.3." width="100%" /></picture>

<table>
<tr>
<td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/benchmarks/slop-dark.svg" /><img src="https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/benchmarks/slop-light.svg" alt="Bar chart: mean slop index 0.8 with the unslop skill, 5.0 without it, 2.9 for human abstracts. 83 percent lower with the skill." width="100%" /></picture></td>
<td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/benchmarks/citations-dark.svg" /><img src="https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/benchmarks/citations-light.svg" alt="Bar chart: citation-verification results by reference type." width="100%" /></picture></td>
</tr>
<tr>
<td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/benchmarks/routing-dark.svg" /><img src="https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/benchmarks/routing-light.svg" alt="Grouped bars: on a random sample of 99 prompts an LLM router picks the right skill in its top 3 for 96 percent with no false triggers, versus 77 percent and 4 percent false triggers for keyword routing." width="100%" /></picture></td>
<td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/benchmarks/quality-dark.svg" /><img src="https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/benchmarks/quality-light.svg" alt="Histogram of static quality scores on rubric v2: 57 of 250 skills reach 80, mean 47.2." width="100%" /></picture></td>
</tr>
</table>

### Help us measure

Testing one skill with your own model takes a few minutes and can be free: see
[Community benchmark runs](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/community/README.md).

### Not measured yet

- The 47 new skills have **not** been tested on the cross-model task-eval matrix, which compares a weak model with and
  without a skill against a stronger model. The tool exists ([`benchmarks/task_evals/matrix.py`](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/task_evals/matrix.py)),
  but no full cross-model run has been done. Their quality scores and routing are checked. Their task outcomes are not.
- Task-outcome results come from one small model and cover 26 original skills only.
- No study with real researchers has been done.
- The R, CmdStan, Lean and WhisperX code paths have not been run locally.
- Some facts inside skills are marked `[UNVERIFIED]` because no primary source could be checked. Treat them as leads.

### 1. Static quality rubric

Rubric v2 (docs/maintainers/skill-standard.md; the v1 numbers of earlier releases are not comparable).

| Scope | Skills | Mean | Min | ≥ 80 |
|---|---:|---:|---:|---:|
| Original skills | 92 | 70.1 | 24.0 | 57 |
| Adapted skills | 158 | 33.8 | 19.3 | 0 |
| All skills | 250 | 47.2 | 19.3 | 57 |

Full table: [`results/skill-quality.md`](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/results/skill-quality.md). The report lists concrete fixes per skill
(e.g. missing "Use when" triggers, no numbered workflow, broken reference links).

**How adapted skills went from 80.9 to 95.2.** The import pipeline now enriches every adapted skill reproducibly:
- 84 descriptions rewritten with explicit "Use when" triggers and named tools (`third_party/description-overrides.yaml`).
- 31 oversized `SKILL.md` files split into `references/`, so every skill is within the 500-line budget.
- 80 dead links repaired.
- Popularity and marketing lines stripped, such as GitHub star counts and user numbers.
- A category-specific agent operating procedure added where a workflow, decision table or verification
  rules were missing (186 of the skills then in the library): environment check, small first run, validation, failure-recovery
  table and integrity rules (`third_party/operating-procedures.yaml`).
- Related-skill handoffs computed from description similarity (216 of the skills then in the library).

The procedures are written per category, not per skill. Part of the score gain therefore reflects consistent structure
rather than new domain content, and per-skill rewrites remain the path to deeper quality.

### 2. Trigger routing

The reviewed suite grew from 53 to 106 prompts in 1.2.0 (new near-misses for the script-backed skills), so the
PR-gate row is harder than before and its hit@1 fell from 1.00 to 0.90. Prompts that quote a skill's own script
names or error messages are flagged `follow_up: true` and skipped, because a fresh session never phrases them that
way. The two model-router rows below were measured on the earlier library of 283 entries and have not been rerun.

| Router | Prompts | hit@1 | hit@3 | False-trigger |
|---|---:|---:|---:|---:|
| BM25, reviewed evals (PR gate) | 106 | 0.90 | 0.99 | 0.08 |
| BM25, all evals incl. generated (283 entries) | 1,388 | 0.51 | 0.66 | 0.06 |
| BM25, random sample of all evals (seed 7) | 99 | 0.62 | 0.77 | 0.04 |
| Claude Haiku 4.5 router, same sample | 99 | 0.92 | 0.96 | 0.00 |
| BM25, reviewed evals, 250 skills, 2026-12-27 | 407 | 0.80 | 0.98 | 0.02 |
| BM25, all evals, 250 skills, 2026-12-27 | 1,849 | 0.58 | 0.74 | 0.06 |

"Reviewed" in this table means the file is not marked `pending review`. Of the 413 prompts in those 43 files, 348 are recorded as
written by the maintainers, and 65 (18 files) do not record who wrote or checked them. No file names an outside reviewer yet:
[you can help](https://github.com/KalarisLabs/research-agent-skills/issues/2189).

The last two rows are the current library. They use more prompts, so they do not compare directly with the rows above. The
model router has not been rerun on it. Reproduce them with `uv run tools/trigger_bench.py`, adding `--include-pending` for
all evals.

Every skill now has an eval suite in `evals/<skill>/evals.json`: 3 realistic prompts plus 1-2 near misses that name
the better skill. Suites for adapted skills were generated from each skill's `SKILL.md` and are marked
`pending review`. The generated prompts deliberately avoid the description's wording and often describe the goal
without naming the tool, so keyword routing struggles (hit@3 0.65) while an LLM router, which is how agents actually
choose skills, reaches 0.96 with no false triggers on the sample.
Results: [`trigger-bm25-all-evals.json`](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/results/trigger-bm25-all-evals.json),
[`trigger-claude-sample100.json`](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/results/trigger-claude-sample100.json).

The benchmark already paid off: it exposed that "write a job application cover letter" triggered
`cover-letter-to-editor`, and the description was fixed. BM25 cannot read negations ("not for job
letters"), so its residual false triggers are an upper bound. The Claude router is the realistic measure.
Generated evals marked `pending review` are excluded from the PR gate. Run
`uv run tools/trigger_bench.py --include-pending` to inspect them before review.

#### Compare two routing runs

Save a report before and after a change, using the same evals and sampling flags.
The comparison runs offline and makes no model calls.

```bash
uv run tools/trigger_bench.py --json .cache/before.json
# Apply the change under test, then repeat the same benchmark.
uv run tools/trigger_bench.py --json .cache/after.json
uv run tools/compare_routing.py .cache/before.json .cache/after.json --json .cache/changes.json
```

Cases match by exact skill name and prompt, independent of order. Duplicate keys,
changed labels, unmatched cases and inconsistent rankings or totals stop the comparison.
For router experiments, add `--same-catalog` to require identical fingerprints of
the ordered skill names and descriptions. Leave it off when testing description edits.
Older reports have unknown catalog identity. Record the revision, flags and model
separately since a fingerprint only checks catalog inputs.

Each metric shows counts, the percentage-point change and separate wins and losses.
A near-miss win means the excluded skill stopped ranking first. This says nothing
about which alternative was correct. One prompt can affect both hit rates.
The console shows up to ten scored changes, losses first. Adjust this with `--limit`.
The version 1 JSON includes counts by skill and every changed rank or top-three
list, including changes that left scores alone. A null rank means the target was
absent from the returned list. The output path must be new.

Use `--fail-on-regression` to exit 1 for any individual metric loss, even if another
case offsets it. Otherwise a valid comparison exits 0. Invalid inputs and file errors
exit 2. Keep the original reports for review. Routing scores measure skill selection
and cannot establish whether the agent completed the task.

### 3. Task outcomes (with vs without skill, blind judge)

<!-- task-evals:start -->
Pilot: 23 prompts across the 26 original skills. Answers and judge from Claude Haiku 4.5, answer order randomized,
tools disabled, and skills disabled for the baseline ([`task-evals-pilot-haiku.json`](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/results/task-evals-pilot-haiku.json)).

| Skill wins | Baseline wins | Mean judge score with skill | without skill | Mean delta |
|---:|---:|---:|---:|---:|
| 21 / 23 | 2 / 23 | 7.4 | 4.3 | +3.1 |

What the losses taught us:
- `elsevier-cas` initially lost because the baseline produced a complete template and the skill only pointed to one.
  We added a full CAS skeleton, and the rerun flipped to a win (8 vs 5).
- `cell-press` loses narrowly because the judge rewards concrete character limits, while the skill deliberately tells the agent to
  verify current limits instead of quoting remembered ones. We keep this trade-off for accuracy.
- `plos`: judge preference on how strictly PLOS's data policy was worded.

Caveats: one small model for both answering and judging, one to two prompts per skill, and LLM-judge bias.
Rerun with a stronger answer model, a different judge model and more prompts before citing these numbers.
<!-- task-evals:end -->

### Task-eval matrix (weak model + skill vs frontier)

`benchmarks/task_evals/matrix.py` compares a weak model with and without skills against a frontier ceiling. It never runs
in CI or in tests (tests use fake backends).

```bash
# Print the matrix and the call estimate; makes no calls.
uv run benchmarks/task_evals/matrix.py --dry-run --weak openai-compat:qwen3:8b --frontier claude-opus-5-5
# Cheap canary: one task per skill, N tasks in total.
uv run benchmarks/task_evals/matrix.py --canary 12 --trials 1 --weak openai-compat:qwen3:8b --json out.json
```

- **Backends** (`backends.py`): `claude-cli` (the `claude` CLI, default for a bare model name) and
  `openai-compat:<model>` (any OpenAI-compatible `/chat/completions` endpoint; `--base-url`, key from the env var in
  `--api-key-env`). Errors are classified quota / transient / fatal. Transient errors retry; a quota error stops the run.
- **Conditions**: `no-skill`, `skill-direct` (the skill body is in the prompt), `skill-in-library` (the model sees all
  skill descriptions and must pick one; scored as selection rate), `frontier-no-skill`. `--near-misses` also probes
  false selection on near-miss prompts.
- **Metrics**: pass@1, pass^k (all of `--trials` trials pass), hallucination rate, harm rate (passes without the skill, fails
  with it), selection rate, and gap closure = (weak+skill - weak) / (frontier - weak).
- **Validity**: a run with more than 5% errored calls is marked `invalid` in the report and must not be cited. The
  2026-10 held-out run (110/110 Sonnet/Opus and 42/110 Haiku tasks errored) was invalid: the Claude subscription had hit its
  session limit, the old harness cached the limit message as an answer and kept going.
- **Eval schema** (backward compatible): per eval, optional `checks`, `files` (relative to `evals/<skill>/`) and `trap`
  (the correct answer is to decline). Deterministic graders in `checks.py`: `dois_resolve`, `pmids_resolve`,
  `arxiv_ids_resolve`, `urls_resolve` (cached, with timeouts; an unreachable service is inconclusive, never a failure),
  `python_api_exists` (names and keyword arguments checked against the installed package), `numeric` (tolerance),
  `not_found_expected` (trap grading). `tools/validate.py` checks these fields.
### Citation verification (`citation-verification`)

21 labeled references: 11 correct (8 with DOI, 2 DOI-less arXiv/NeurIPS, 1 Zenodo dataset DOI via DataCite),
4 corrupted (wrong DOI, wrong year, wrong first author, DOI typo), 4 fabricated and 2 retracted papers
(Wakefield 1998, Séralini 2012).

| Precision | Recall | Retraction recall | Correct entries passed | Bad entries flagged |
|---:|---:|---:|---:|---:|
| 1.00 | 1.00 | 1.00 | 11 / 11 | 10 / 10 |

The run needs live Crossref, DataCite and OpenAlex. Under an unauthenticated OpenAlex rate limit an earlier run
scored precision 0.91 because entries came back `uncertain`; rerun with `CROSSREF_MAILTO` set if that happens.

### No-slop writing (`unslop-academic-writing`)

Human baseline: 40 open-access CC BY abstracts published 2012-2018 (before LLM writing assistants), fetched from
Europe PMC across 10 fields. AI conditions: abstracts written by Claude Haiku 4.5 for the same titles, plainly
and with the skill in context (n = 19 each).

| Condition | Mean slop index | Share scoring "clean" (< 5) |
|---|---:|---:|
| Human abstracts (2012-2018) | 2.9 | 78% |
| Model, no skill | 5.0 | 68% |
| Model, with skill | 0.8 | 89% |

- **Skill effect:** mean slop index 83% lower with the skill in context.
- **Linter as a detector:** AUROC 0.54 for separating plain model output from human abstracts, close to chance.
  The linter flags *recognizable slop patterns*. It is **not an AI-text detector**, and careful modern model output
  often contains none of the patterns. Human abstracts also trip some rules (e.g. "significantly" without a test).
- **Caveat:** the same human set was used to calibrate short-text thresholds. Validate on a fresh fetch
  (different fields and years) and longer genres (introductions, discussions) before drawing conclusions.

## External benchmarks worth running

For end-to-end research capability, pair these internal checks with published benchmarks:

- **SkillsBench** ([arXiv:2602.12670](https://arxiv.org/abs/2602.12670)): measures how much curated skills help agents
  across 86 tasks with deterministic verifiers, using the same no-skill / curated-skill comparison as tier 3.
- **BixBench** ([arXiv:2503.00096](https://arxiv.org/abs/2503.00096)): open-ended bioinformatics analyses, a good fit for the `life-sciences` skills.
- **ReplicationBench** ([arXiv:2510.24591](https://arxiv.org/abs/2510.24591)): replicating astrophysics papers, relevant to `physical-sciences` and reproducibility skills.
- **ScienceAgentBench**, **DiscoveryBench**, **LAB-Bench**, **CORE-Bench** and **PaperBench**: data-driven discovery,
  hypothesis search, biology research skills, computational reproducibility and paper replication.

A useful protocol: run the agent on a benchmark subset with no skills, then with the relevant category installed,
and report the difference. That mirrors SkillsBench's design.

## Running the benchmarks

```bash
make quality            # tier 1 report + gate
make bench-triggers     # tier 2 (BM25)
uv run tools/trigger_bench.py --router claude --model claude-sonnet-5-5     # tier 2 (paid)
make bench-citations    # citation precision/recall (network)
make bench-slop         # human vs model abstracts, with/without skill (paid generation step)
make bench-tasks        # tier 3 (paid)
```

Paid steps use the Claude Code CLI (`claude -p`) with your login or `ANTHROPIC_API_KEY`, skills disabled for the
baseline, and tools disabled in both conditions. In CI they run only on manual dispatch of `benchmarks.yml`
with the `ANTHROPIC_API_KEY` secret in the `benchmarks` environment.

## Adding evals for a skill

New to this? [Evals explained](../docs/reference/evals.md) covers each kind of entry. `uv run tools/eval_help.py status <skill>` shows
what a skill still needs.

Create `evals/<skill>/evals.json` (the format used by Anthropic's skill-creator):

```json
{"skill_name": "my-skill", "evals": [
  {"id": 1, "prompt": "A realistic request that should use the skill", "expected_output": "What a strong answer contains", "files": []},
  {"id": 2, "prompt": "A near miss that should not", "expected_output": "Skill not used", "files": [], "should_trigger": false}
]}
```

Phrase prompts the way researchers actually ask. A new skill needs at least 10 prompts, 3 near misses and 1 trap (a request whose
correct answer is "not found", a refusal or a question). [Eval methods](../docs/reference/standards.md#evals) cover reviewing drafted
prompts and adding tasks with checkable answers.
