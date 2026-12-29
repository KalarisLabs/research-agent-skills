---
license: mit
language:
  - en
size_categories:
  - 1K<n<10K
task_categories:
  - text-generation
pretty_name: Research Agent Skills Evaluation Prompts
---

# Research Agent Skills Evaluation Prompts

These prompts test how agents select and use research skills. Each line of `evals.jsonl` contains one
prompt and a description of the intended behavior. Do not treat these descriptions as independently
verified ground-truth answers.

## Fields

| Field | Meaning |
|---|---|
| `skill` | Name of the source evaluation suite. A near miss asks the agent to avoid this skill. |
| `id` | Integer or string identifying the prompt within its suite. |
| `prompt` | Original user request. |
| `expected_output` | Intended behavior, or an empty string if omitted. |
| `files` | Paths relative to `evals/<skill>/`. Defaults to an empty list. |
| `provenance` | Original suite-level provenance, or an empty string if absent. |
| `reviewed` | Boolean derived from the suite's review marker as described below. |
| `commit` | Full Git HEAD revision at export time. |

The export includes near misses, traps, follow-ups and tasks with automated checks. For routing labels
such as `should_trigger` and grading rules such as `checks`, consult the original
[`evals/<skill>/evals.json` files](https://github.com/KalarisLabs/research-agent-skills/tree/main/evals)
at the recorded commit. Using `skill` alone as the correct routing label would mislabel near misses.

## Review status

At [`a7c11e9`](https://github.com/KalarisLabs/research-agent-skills/commit/a7c11e98d532c288c64ea58265793f08d4f5eb8e),
250 suites contained 1,861 prompts. Counts can change with each revision.

| Suite provenance | `reviewed` | Prompts |
|---|---|---:|
| Contains `pending review` (case-insensitive) | false | 1,448 |
| Present without that marker | true | 348 |
| Missing | true | 65 |

The repository's routing benchmark uses the pending marker to identify unreviewed suites. Under this
convention 413 prompts count as reviewed. This flag does not establish individual human review.
The 65 prompts without provenance have unknown review histories. Model-generated prompts may contain errors.

## Reproduce and cite

For publication, start from a clean checkout of the intended
[repository](https://github.com/KalarisLabs/research-agent-skills) revision. Run
`uv run tools/export_evals.py` to write `dist/evals/evals.jsonl` in UTF-8, sorted by skill and then by ID
(integers in numeric order, followed by strings in lexical order).

The dataset uses the repository's [MIT license](https://github.com/KalarisLabs/research-agent-skills/blob/main/LICENSE).
Cite Research Agent Skills by Sayan Chowdhury and Kalaris Labs using
[`CITATION.cff`](https://github.com/KalarisLabs/research-agent-skills/blob/main/CITATION.cff)
and include the exported `commit` to identify the snapshot.
