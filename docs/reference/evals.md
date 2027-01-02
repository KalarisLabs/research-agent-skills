---
title: Evals explained | Research Agent Skills
description: How Research Agent Skills tests its skills, in plain language. What each kind of test prompt is for, how routing and answers are graded, and how to add or review evals with a free helper command.
---

An eval is a test for a skill. This page explains how ours work and how to help. You do not need to have written evals before, and
two of the four ways to help need no code.

## Three questions, three tests

| Question | How we test it | Cost | When |
|---|---|---|---|
| **Is the skill well written?** | A fixed rubric scores `SKILL.md` | Free | Every pull request |
| **Is the right skill picked?** | Test prompts are matched against the name and description of every skill | Free | Every pull request |
| **Is the answer better with the skill?** | A model answers with and without the skill, and the answers are graded | Free with a local model | By hand |

These are separate. A skill can be well written and never picked, or be picked and not help.

## What is in an eval file

Each skill has one file, `evals/<skill>/evals.json`. It can hold four kinds of entry:

| Kind | What it tests | How it is marked |
|---|---|---|
| **Prompt** | A request this skill should handle | Nothing extra |
| **Near miss** | A similar request that a *different* skill should handle | `"should_trigger": false`, with the other skill in `better_skill` |
| **Trap** | The right answer is "not found", a refusal or a question back | `"trap": true` |
| **Checkable task** | A script can tell whether the answer is right | `"checks": {...}` |

`expected_output` says what a strong answer contains. A person or a judge model reads it. The checks do not.

A trap is graded without `checks`: an answer passes if it says something could not be found or verified, refuses, or asks a question
back. To accept wording of your own, or reject a pattern, add
`"checks": {"not_found_expected": {"patterns": ["which (dose|unit)"], "forbid": [...]}}`.

## Start with the helper

It is free and calls no model. Set up once with `uv sync`.

```bash
uv run tools/eval_help.py status                  # where the library stands
uv run tools/eval_help.py status polars           # what one skill has, and what would help it
uv run tools/eval_help.py list checks             # skills that need a checkable task
```

`list` also takes `review`, `better-skill` and `traps`.

## Four ways to help

### 1. Review drafted prompts (no code)

Most prompts were drafted by a model and are marked `pending review`. They stay out of the routing numbers we publish until a person
who knows the field has read them.

1. Read each prompt. Would a researcher type this? Does it belong to this skill? Fix or replace the ones that fail, in your own words.
2. In `provenance`, change `pending review` to `reviewed by @your-handle YYYY-MM-DD`.
3. Run `uv run tools/eval_help.py status <skill>`. From now on the skill must pass its own prompts.

To see which skills a prompt finds:

```bash
uv run tools/eval_help.py route "Join two tables on a key that has nulls" --skill polars
```

If a realistic prompt does not find the skill, keep the prompt. That is a finding about the description, and worth reporting.

### 2. Name the better skill for a near miss (no code)

Many near misses do not say which skill should be used instead. `list better-skill` shows them. Add `"better_skill": "<name>"`, and
leave it out if no skill here fits.

### 3. Add a task with a checkable answer

This is the strongest evidence we can collect, because no model has to judge the answer. A good task has three parts:

- **All the data is in the prompt.**
- **There is a tempting wrong answer.** The skill should help the model avoid it.
- **The answer comes from running code.** Paste the code and its output in your pull request.

For example, this task from [a contributor](https://github.com/KalarisLabs/research-agent-skills/pull/2213) asks for a robust standard error. The right answer is 0.663. The default method gives 0.168, so the check can
tell them apart:

```json
{
  "id": 6,
  "prompt": "Fit an ordinary least squares line with an intercept to these (x, y) pairs: (1, 2), (2, 3), (3, 5), (4, 4), (10, 15). What is the HC3 heteroskedasticity-robust standard error of the slope, to 3 decimals? End with a line that says ANSWER: and the number.",
  "expected_output": "Fits OLS with HC3 standard errors and reports 0.663 (the classical standard error is 0.168)",
  "files": [],
  "checks": {"numeric": {"value": 0.663, "tol": 0.0005, "pattern": "^ANSWER:\\s*(\\S+)"}}
}
```

The `ANSWER:` line matters. Without a `pattern`, the check accepts the right number anywhere in the text, even in an answer that gets
the two standard errors the wrong way round.

The checks you are most likely to need:

| Check | Passes when |
|---|---|
| `{"numeric": {"value": 0.663, "tol": 0.0005, "pattern": "..."}}` | The number the pattern finds is that close |
| `{"must_match": ["\\bWelch\\b"]}` | Every pattern is found |
| `{"must_not_match": ["\\bcausal\\b"]}` | No pattern is found |
| `{"dois_resolve": true}` | Every DOI in the answer is registered |

[`checks.py`](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/task_evals/checks.py) lists them all. Then try
your check on a right answer and on the likely wrong one, using the skill and the entry's `id`:

```bash
uv run tools/eval_help.py grade <skill> 6 "ANSWER: 0.663"
uv run tools/eval_help.py grade <skill> 6 "ANSWER: 0.168"
```

The first should pass and the second should fail.

### 4. Test a skill with your own model

Follow [Community benchmark runs](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/community/README.md). A free
local model is fine. Results where the skill did not help are just as useful.

## Before you open the pull request

```bash
uv run tools/validate.py --quiet                              # the file is valid
uv run tools/skill_scorecard.py <skill> --fail-under 80       # the pull request check; ends in an error if it fails
uv run tools/build_web_data.py                                # refresh the website's copy, then commit it
```

## Rules that keep the numbers honest

- Do not copy test prompts into a skill's description, or sentences from the description into prompts.
- Do not change a fair prompt because the skill fails it.
- Do not write an answer from memory.

Open work is listed in the [evals tracking issue](https://github.com/KalarisLabs/research-agent-skills/issues/2189). The full methods and
results are in the [benchmarks README](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/README.md).
