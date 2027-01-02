---
title: "Write a research skill"
sidebarTitle: "Write a research skill"
description: Turn a method your lab repeats into a skill, from scaffolding to a passing validator.
---

# Write a research skill

A skill is a good home for a method you repeat: a checklist your lab uses, a script you trust, a conversion you do by hand. This page builds one small skill step by step and shows the real output of each command.

## 1. Pick a method with a checkable result

Choose something with a right answer you can verify, such as a unit conversion or a sample-size rule. Avoid vague tasks ("write better prose"). The skill needs a script for the part that must be exact.

## 2. Scaffold

```bash
python skills/research-skill-creator/scripts/new_skill.py unit-conversion \
  --category mathematics-and-formal-methods \
  --description "Convert units between metric and imperial. Use when a researcher needs to convert measurements." \
  --scripts --references
```

Real output:

```
created skills\unit-conversion and evals\unit-conversion/evals.json
next: fill in SKILL.md, then run  uv run tools/validate.py skills/unit-conversion
```

This creates `skills/unit-conversion/SKILL.md`, `scripts/`, `references/`, and `evals/unit-conversion/evals.json`.

## 3. Write the description and "when not to use it"

The description is how the agent decides to use the skill. Say what it does and when to use it. Then add a `## When to use / when not` section naming neighbour skills, so the agent does not pick the wrong one.

## 4. Add a script and facts with sources

Put the exact part in `scripts/` (standard library only if you can). Put facts with a source in `references/facts.yaml`. Do not put secrets or private data in the skill.

## 5. Write 5 test prompts

Edit `evals/unit-conversion/evals.json`. Include at least one prompt where the skill should **not** be used, with `"should_trigger": false` and `better_skill`. See [evals explained](/reference/evals).

## 6. Validate, score and benchmark

```bash
uv run tools/validate.py skills/unit-conversion
```

Real output (before filling in evals):

```
ERROR   unit-conversion: has 2 evals / 1 near-misses; script-backed skills need >= 10 / >= 3
WARNING unit-conversion: metadata.tags is empty (comma-separated search tags; adapted skills: third_party/tag-overrides.yaml)

1 skills checked: 1 errors, 1 warnings
```

Score the skill:

```bash
uv run tools/skill_scorecard.py unit-conversion
```

Real output:

```
 24.0  unit-conversion  Needs Work [NEEDS WORK] (34 lines)
```

Routing benchmark (runs on the whole library, free):

```bash
uv run tools/trigger_bench.py --json benchmarks/results/trigger-bm25.json
```

Fix the errors until `validate.py` reports 0 errors.

## What we accept and what we do not

See "What we accept" in [CONTRIBUTING.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/CONTRIBUTING.md). In short: real methods with checkable results, no private data, no secrets, standard library preferred, and a passing validator.

## Clean up

Do not commit the example skill. Remove `skills/unit-conversion/` and `evals/unit-conversion/` before you open the pull request. The guide only shows the steps.