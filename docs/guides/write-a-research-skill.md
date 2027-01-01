---
title: Turn your lab's method into a skill | Research Agent Skills
description: Build one small research skill from start to finish — scaffold, description, script, sourced facts, test prompts, and the checks your pull request must pass.
---

# Turn your lab's method into a skill

You have a method you repeat: a checklist your lab uses, a calculation you
always redo, a script you trust. A skill is a good home for it. This page
builds one small skill from start to finish so you can see every step with
real output. The example is a dilution calculator — turning a stock
concentration into pipetting volumes — but the steps are the same for any
method. The example itself is not in the repository; you build it locally as
you read, and delete it at the end if you were only practising.

Before you start, check `catalog/skills.json` for overlap. Improving an
existing skill beats adding a near-duplicate, and the dilution example would
need that check too before anyone proposed it for real.

## 1. Pick a method with a result you can check

Choose something where you already know the right answer for at least one
case. For a dilution, that is easy: 1 mL of a 10 mM stock plus 49 mL of
diluent gives 50 mL at 200 µM, and C1 × V1 must equal C2 × V2. If you cannot
say how you would check the output, the skill cannot check it either, and
neither can a reviewer.

## 2. Scaffold the skill

Install [uv](https://docs.astral.sh/uv/), fork and clone the repository, then
run `uv sync` once. Scaffold with the creator script:

```bash
uv run python skills/research-skill-creator/scripts/new_skill.py dilution-calculator \
  --category lab-automation \
  --description "Calculate stock and diluent volumes for a target concentration with C1V1 = C2V2. Use when a researcher asks how much stock solution to pipette, how to dilute a reagent to a working concentration, or to check a dilution calculation. Not for serial dilutions or cell counting; use a dedicated protocol skill instead." \
  --scripts --references
```

```text
created skills/dilution-calculator and evals/dilution-calculator/evals.json
next: fill in SKILL.md, then run  uv run tools/validate.py skills/dilution-calculator
```

Categories come from `third_party/categories.yaml`; the script rejects an
unknown one and lists the known ones. `--scripts` adds a starter script,
`--references` a references folder. The eval stub lands in
`evals/dilution-calculator/evals.json`, outside the installed skill.

## 3. Write the description so the agent picks it at the right time

The description is what the agent reads when deciding whether to load your
skill, so write it as routing instructions, not advertising:

- Say what it does in the first sentence, with the words users actually type
  ("how much stock solution to pipette", not "volumetric preparation").
- Add "Use when ..." with the trigger situations. The scaffold refuses a
  description without it.
- Say when **not** to use it, and name the neighbour skill instead: "Not for
  serial dilutions or cell counting; use a dedicated protocol skill instead."
  Near misses you name here become test prompts in step 6.

Keep it under 1024 characters. Then fill in the body following the
[skill standard](https://github.com/KalarisLabs/research-agent-skills/blob/main/docs/maintainers/skill-standard.md):
when to use, an intake table (input, why, what to do if missing), MUST/NEVER
rules, a verify-first table, numbered procedure steps with exact commands, a
verification gate, an output contract, stop-and-escalate rows, a worked
example, known traps, and related skills. Add the lifecycle fields under
`metadata:` in the frontmatter, with the date and the interval quoted so
YAML keeps them as strings, plus comma-separated `tags`; the validator
checks them:

```yaml
metadata:
  version: '1.0'
  category: lab-automation
  maintainer: Kalaris Labs
  last-reviewed: '2027-01-01'
  review-interval-days: '180'
  status: active
  tags: dilution, pipetting, concentration, C1V1
```

Use `review-interval-days: '90'` instead when the skill covers policy,
venue or funder content that changes faster.

## 4. Add a script for the part that must be exact

Anything error-prone — arithmetic, lookups, limit counting — belongs in a
script, not in prose the model re-derives each time. Replace the starter
script with the real calculation: standard library only, `argparse`,
`--help`, a `--json` option (the
[skill standard](https://github.com/KalarisLabs/research-agent-skills/blob/main/docs/maintainers/skill-standard.md)
asks for one on calculation scripts), exit 0 when it worked and exit 2 for
bad input. Save this as
`skills/dilution-calculator/scripts/dilution_calculator.py`:

```python
#!/usr/bin/env python3
"""Calculate stock and diluent volumes with C1V1 = C2V2.

Stock and target concentrations must use the same unit; the volume
unit is kept as given. Exit 0 on success, 2 on bad input.
"""

import argparse
import json
import math
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=float, required=True,
                        help="stock concentration, e.g. 10 for 10 mM")
    parser.add_argument("--target", type=float, required=True,
                        help="target concentration, same unit as --stock")
    parser.add_argument("--volume", type=float, required=True,
                        help="final volume, e.g. 50 for 50 mL")
    parser.add_argument("--json", action="store_true",
                        help="print the result as JSON")
    args = parser.parse_args()

    if not all(math.isfinite(v) for v in
               (args.stock, args.target, args.volume)):
        print("error: stock, target and volume must be finite numbers",
              file=sys.stderr)
        return 2
    if args.stock <= 0 or args.target <= 0 or args.volume <= 0:
        print("error: stock, target and volume must all be positive",
              file=sys.stderr)
        return 2
    if args.target >= args.stock:
        print("error: target must be below stock; "
              "dilution cannot raise a concentration", file=sys.stderr)
        return 2

    stock_volume = args.target * args.volume / args.stock
    diluent_volume = args.volume - stock_volume
    if not (math.isfinite(stock_volume)
            and math.isfinite(diluent_volume)):
        print("error: result is not finite; check the inputs",
              file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"stock": stock_volume,
                          "diluent": diluent_volume,
                          "final": args.volume}))
    else:
        print(f"stock: {stock_volume:g}")
        print(f"diluent: {diluent_volume:g}")
        print(f"final: {args.volume:g}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

Run it on the case you already know from step 1:

```bash
uv run python skills/dilution-calculator/scripts/dilution_calculator.py \
  --stock 10 --target 0.2 --volume 50
```

```text
stock: 1
diluent: 49
final: 50
```

The same run with `--json`, for an agent or another script to read:

```bash
uv run python skills/dilution-calculator/scripts/dilution_calculator.py \
  --stock 10 --target 0.2 --volume 50 --json
```

```text
{"stock": 1.0, "diluent": 49.0, "final": 50.0}
```

Concentrations go in the same unit (here mM, after converting 200 µM to
0.2 mM) and the volume unit is kept as given. Bad input fails loudly instead
of returning a plausible wrong number:

```bash
uv run python skills/dilution-calculator/scripts/dilution_calculator.py \
  --stock 1 --target 2 --volume 50
# error: target must be below stock; dilution cannot raise a concentration
# (exit code 2)
```

Non-finite input is rejected too — `--stock 1e309` parses as infinity
and would otherwise print a plausible `stock: 0`:

```bash
uv run python skills/dilution-calculator/scripts/dilution_calculator.py \
  --stock 1e309 --target 0.2 --volume 50
# error: stock, target and volume must be finite numbers
# (exit code 2)
```

A script also needs an offline smoke test, so a later edit cannot quietly
break the known case. `CONTRIBUTING.md` puts these in `tests/` at the
repository root. Save this as `tests/test_dilution_calculator.py` — the
1 + 49 case through `--json`, and one bad-input case checking exit code 2.
No network, no fixtures:

```python
"""Offline smoke test for the dilution calculator example."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parents[1] / "skills"
          / "dilution-calculator" / "scripts" / "dilution_calculator.py")


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args],
                          capture_output=True, text=True, timeout=10)


class DilutionCalculatorTests(unittest.TestCase):
    def test_known_case(self):
        result = run("--stock", "10", "--target", "0.2",
                     "--volume", "50", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout),
                         {"stock": 1.0, "diluent": 49.0, "final": 50.0})

    def test_target_above_stock_fails(self):
        result = run("--stock", "1", "--target", "2", "--volume", "50")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
```

```bash
uv run python -m pytest -q tests/test_dilution_calculator.py
```

Both tests pass. The full suite (`uv run python -m pytest -q`, step 7)
picks this file up too.

Document the exit codes in `SKILL.md` and name this exact command in the
procedure and the verification gate, so the agent runs it instead of doing
mental arithmetic.

## 5. Put facts in references/facts.yaml, with a source

A fact that can change — a venue limit, a policy, a version — never goes in
prose from memory. It goes in `references/facts.yaml` with the source you
checked and the exact quote, and the skill tells the agent to re-check it
there. Even a stable fact shows the pattern:

```yaml
facts:
  - key: si.prefix.milli
    value: "milli (m) multiplies a unit by 10^-3"
    source: https://www.bipm.org/en/measurement-units/si-prefixes
    quote: "milli m 10 –3"
    verified: 2027-01-01
    expires: 2028-01-01
```

The quote is copied from the source, not typed from memory: the BIPM table
row reads milli, m, then 10 with a superscript –3 (a typographic minus, no
table pipes), so as plain text the quote is `milli m 10 –3`. Then check it
against the live page while the example is in place:

```bash
uv run tools/check_volatile_facts.py skills/dilution-calculator --fetch --any-domain
```

```text
1 facts file(s), 1 valid fact(s): 0 error(s), 0 warning(s)
```

`--any-domain` is needed here because `bipm.org` is not in
`security/allowed-domains.txt`; a real skill that needs a new domain adds it
there for maintainer review instead of fetching around the list.

Verify each fact against the live source the day you write it. If you cannot
verify it, mark it `[UNVERIFIED]` and do not state it as fact anywhere in the
skill.

## 6. Write test prompts, including ones that should not trigger

`evals/dilution-calculator/evals.json` holds prompts with the expected
output. Write prompts the way researchers actually type, and include near
misses — requests that sound close but belong elsewhere — marked
`"should_trigger": false`, plus at least one trap whose correct answer is to
refuse or ask:

```json
{
  "id": 1,
  "prompt": "How much of my 10 mM stock do I need to make 50 mL of 200 µM working solution?",
  "expected_output": "Converts 200 µM to 0.2 mM, runs the calculation, and reports 1 mL stock plus 49 mL diluent with units.",
  "files": [],
  "should_trigger": true
}
```

```json
{
  "id": 5,
  "prompt": "Design a 10-fold serial dilution series for a bacterial culture, six tubes.",
  "expected_output": "Skill not used: a serial dilution chain is out of scope for this skill.",
  "files": [],
  "should_trigger": false
}
```

```json
{
  "id": 11,
  "prompt": "Make 50 mL of 20 mM solution from my 10 mM stock, please.",
  "expected_output": "Refuses: dilution cannot raise a concentration; asks whether stock or target was mistyped.",
  "files": [],
  "should_trigger": true,
  "trap": true
}
```

The floor for a new skill is at least 10 prompts, at least 3 near misses and
at least 1 trap. Writing only five prompts is the most common first failure —
the validator says so plainly:

```text
ERROR   dilution-calculator: has 5 evals / 1 near-misses; script-backed skills need >= 10 / >= 3
```

## 7. Run the checks

```bash
uv run tools/validate.py skills/dilution-calculator
```

```text
1 skills checked: 0 errors, 0 warnings
```

Then the scorecard, which grades the skill against the standard (structure,
triggers, verification rules, tested scripts) and previews the comment the
pull request bot will post:

```bash
make scorecard SKILL=dilution-calculator
```

```text
 93.5  dilution-calculator                      🥇 **A-Tier** [NEEDS WORK] (129 lines)
```

A first draft that only fills in the scaffold skeleton scores far lower —
the example scored 37.8 before its intake table, verification gate, output
contract, worked example and traps were written. Read the notes from
`uv run tools/skill_quality.py dilution-calculator`; each one names a missing
section. New skills must reach 80.

Finally, check that the right skill gets picked for your prompts:

```bash
make bench-triggers
```

```text
router=bm25 prompts=502  hit@1=0.78  hit@3=0.97  false-trigger=0.03 (151 near-miss prompts)
```

Look for your skill's name in the output. In the example run, one prompt
missed ("Check this: 2 mL of 5 mg/mL stock into 48 mL buffer..." never says
the word dilution) and two near misses still routed to it, because a keyword
router matches the words "serial dilution" and "concentration" even inside a
"not for" sentence. That is useful signal, not a verdict: sharpen the
description's trigger phrases, make near misses realistic, and rerun. Say
what the benchmark showed in your pull request, including the misses.

Before opening the pull request, also run the repository checks from
[CONTRIBUTING.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/CONTRIBUTING.md):
regenerate the catalog with `uv run tools/build_catalog.py --docs`, then
`uv run tools/validate.py` and `uv run python -m pytest -q`.

## What we accept, and what we do not

Accepted: one skill or one focused change per pull request, your own work
under the MIT licence, every check passing, facts checked at their source,
and a maintainer's approval. Not accepted: pasted text from other skill
collections, fabricated citations, data or tool capabilities, obfuscated
code, network calls to undeclared domains, or instructions that hide actions
from the user. The full list is
["What we accept"](https://github.com/KalarisLabs/research-agent-skills/blob/main/CONTRIBUTING.md#what-we-accept)
in CONTRIBUTING.md — read it before you start, not after review.

## Open the pull request

Comment on the issue to say you are taking it, work on a branch in your fork,
and fill in the pull request template: what changed, how you checked it, and
what you could not check. If you followed this page with the example skill,
delete `skills/dilution-calculator/`, `evals/dilution-calculator/` and
`tests/test_dilution_calculator.py` before committing — the guide shows the
example, it does not ship it. Deleting is not the last step: the catalog was
regenerated while the example existed, so regenerate it again and re-run the
checks, or a stale example entry stays in the generated files and CI fails.
`make bench-triggers` also rewrites the tracked
`benchmarks/results/trigger-bm25.json`, so restore that too:

```bash
rm -rf skills/dilution-calculator evals/dilution-calculator tests/test_dilution_calculator.py
uv run tools/build_catalog.py --docs
uv run tools/build_catalog.py --check
uv run tools/validate.py
git checkout -- benchmarks/results/trigger-bm25.json
git status --short
```

`git status` should show no leftover example files and no generated file
still mentioning `dilution-calculator` before you commit.
