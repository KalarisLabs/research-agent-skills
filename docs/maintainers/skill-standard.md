# Skill standard v2

Applies to every new or rewritten skill. A copyable starting point is in
[`skill-template/`](skill-template/). The rubric that scores these sections is `tools/skill_quality.py`.

Purpose: a cheap or weak model that follows the skill should reach the result a frontier model would, without inventing
citations, numbers, APIs, limits or policies. Prose tells, scripts do, gates check.

## Why this standard exists

Evidence from the 2026-12-18 audits (32-skill anti-hallucination sample, 283-skill gate audit):

| Finding | Consequence in the standard |
|---|---|
| Mean pattern score 10.7/18. Weakest patterns: freshness (14 of 32 skills scored 0), look-it-up rule (13 zeros), output contract (11 zeros). | Required `Rules`, `Verify first`, `Output contract` sections and `references/facts.yaml`. |
| Old rubric gave verification credit for one regex hit ("confirm", "check the"). 186 adapted skills got their rules from pasted category boilerplate. | The rubric scores substance per section. A pasted generic "Agent operating procedure" block earns at most half credit. |
| Only 1 original and 12 adapted skills carried any "last verified" date; 39 mention Python 3.7-3.9 and 16 name retired models. | `last-reviewed`, `review-interval-days`, `status` in frontmatter; volatile facts only in `facts.yaml`. |
| Haiku with five skills scored below no-skill (abstract-and-title, reference-manager-interop, paper-corpus-rag, rebuttal-and-response-to-reviewers, arxiv-submission). Long, branching prose and unchecked steps hurt weak models. | One default path, exact commands, scripts for anything checkable, a verification gate. |
| Claim audit found SKILL.md telling the agent to run scripts that do not exist. | Procedure names real commands; `tools/claim_audit.py` checks them. |
| No trap tasks existed, so abstention was never measured. | Eval floor includes a trap, plus near misses. |

## Hard rules

- SKILL.md is about 100-300 lines (hard max 500). Detail goes in `references/*.md`, one level deep. The procedure says
  exactly when to read each file ("Read references/nih.md before step 3").
- Give one default path. Put alternatives in references only.
- Anything error-prone or factual (lookups, arithmetic, statistics, limit counting, format checks) is a script in
  `scripts/`: standard library first, `argparse`, `--json` output, exit 0 = pass, 1 = check failed, 2 = usage or
  input error, HTTP timeouts, UTF-8 console setup. New network domains go in `security/allowed-domains.txt`.
- Never write a time-sensitive fact (page limit, policy, version, deadline, fee, model ID) as bare prose. Put it in
  `references/facts.yaml` and tell the agent to re-check it at the source.
- Name exact commands and paths: "run `python scripts/check_limits.py draft.md --req requirements.yaml`", not
  "check the limits".
- No pasted generic boilerplate. Stop and escalate rows must be specific to the domain.

## Frontmatter

```yaml
---
name: <folder-name>
description: <what it does>. Use when <triggers, with tool names users type>. Not for <near misses>; use <other-skill> instead.
license: MIT
compatibility: <runtime, pinned versions, network/credential needs>
metadata:
  version: '1.0'
  category: <id from third_party/categories.yaml>
  maintainer: Kalaris Labs
  last-reviewed: 'YYYY-MM-DD'
  review-interval-days: '180'      # 90 for policy, venue or funder content
  status: active                   # active | deprecated
  superseded-by: <skill-name>      # only with status: deprecated; the target must exist
  tags: comma, separated
---
```

`tools/validate.py` checks the three lifecycle fields: `last-reviewed` must be an ISO date, `review-interval-days` a
positive integer, `status` one of `active` or `deprecated`, and `superseded-by` must name an existing skill.

## Body sections, in this order

1. `## When to use / when not`: 3-6 bullets naming neighbour skills.
2. `## Intake`: required inputs as a table (input | why | if missing: ask / stop / safe default).
3. `## Rules`: MUST/NEVER list first. Always includes: "Do not state `<facts of type X>` from memory; get them with
   `<script/source>`. If a lookup fails, write `[UNVERIFIED: reason]` and keep going; never fill the gap."
4. `## Verify first`: table of fact | where to check | how (script/URL) | the `facts.yaml` key.
5. `## Procedure`: numbered steps. Each step has an action, the exact command, the expected output, and when it is
   done. Use decision tables instead of "consider". Steps cannot be skipped; state "do not stop until step N passes".
6. `## Verification gate`: the command(s) that must exit 0 before the work counts as done. Maximum 2 fix-and-rerun
   loops, then report what still fails.
7. `## Output contract`: exact template or JSON schema. Every claim, number and citation carries provenance (source
   ID, URL or script output) and a status: `verified | unverified | missing | not-applicable`. Include a "Not
   checked" list.
8. `## Stop and escalate`: at least 3 rows specific to the domain (situation | action).
9. `## Worked example`: one short realistic input and output, plus one case whose correct output is "unverified",
   "not found" or "cannot do". Longer examples go in `references/examples.md`.
10. `## Known traps`: API quirks and misleading defaults, each with the date it was observed.
11. `## Related skills`: name | switch when.

## references/facts.yaml

```yaml
facts:
  - key: nih.r01.research_strategy_pages
    value: "12"
    source: https://grants.nih.gov/...
    quote: "exact sentence from the source"
    verified: 2026-12-18
    expires: 2027-06-18
```

Verify each fact against the live source the day you write it and paste the quote. If you cannot verify it, mark it
`[UNVERIFIED]` and do not state it as fact.

## Evals (new skills)

`evals/<name>/evals.json` uses the existing schema (`skill_name`, `provenance`, `evals[]` with `id`, `prompt`,
`expected_output`, `files`) plus optional per-eval `checks` (deterministic check names with args) and `trap: true` for
tasks whose correct answer is not-found, refuse or ask. Floor for new skills: at least 10 prompts, at least 3 near
misses, at least 1 trap. `tools/validate.py` and `tools/skill_scorecard.py` enforce it.

## Gates

| Command | What it enforces |
|---|---|
| `uv run tools/validate.py` | Spec, lifecycle metadata, eval floor |
| `uv run tools/skill_quality.py` | v2 rubric; ratchet against `tools/quality_baseline.json` (a listed skill may not drop; new skills must reach the threshold). `--ratchet` raises baseline entries; never lower them by hand |
| `uv run tools/skill_scorecard.py <skill>` | v2 breakdown, eval floor, routing counts |
| `uv run tools/trigger_bench.py` | Whether the right skill is picked |

## Reference skills to copy from

`skills/13c-metabolic-flux`, `skills/paper-lookup`, `skills/citation-verification`,
`skills/ontology-term-resolution`, `skills/scientific-writing`.
