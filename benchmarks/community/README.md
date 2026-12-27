# Community benchmark runs

Does a skill help the model **you** use? Our own runs cover few models, so runs from other people are useful, including
runs where the skill made no difference or made things worse.

You, or your agent, can test one skill in a few minutes. Grading uses fixed checks, not another model.

## Run one skill

Pick a skill from the list in the [benchmark issue](https://github.com/KalarisLabs/research-agent-skills/issues?q=is%3Aissue+is%3Aopen+label%3Abenchmark),
then set up the repository with `uv sync`.

**1. See how many model calls it makes.** This makes no calls:

```bash
uv run benchmarks/task_evals/matrix.py --skills citation-verification --conditions no-skill skill-direct \
  --weak openai-compat:qwen3:8b --dry-run
```

**2. Run it**, with a local model (free) or a hosted one (may cost money):

```bash
# Local, with Ollama running. A server on this computer is not sent any API key.
uv run benchmarks/task_evals/matrix.py --skills citation-verification --conditions no-skill skill-direct \
  --weak openai-compat:qwen3:8b --json benchmarks/community/citation-verification--qwen3-8b.json

# Claude, with your Claude Code login or ANTHROPIC_API_KEY
uv run benchmarks/task_evals/matrix.py --skills citation-verification --conditions no-skill skill-direct \
  --weak claude-haiku-5-5 --json benchmarks/community/citation-verification--claude-haiku-5-5.json

# Any other service with an OpenAI-compatible API. Name the variable that holds the key; never type the key itself.
uv run benchmarks/task_evals/matrix.py --skills citation-verification --conditions no-skill skill-direct \
  --weak openai-compat:MODEL --base-url https://HOST/v1 --api-key-env YOUR_KEY_VARIABLE \
  --json benchmarks/community/citation-verification--MODEL.json
```

`no-skill` is the model alone. `skill-direct` is the same model with the skill's text. Each task runs three times.

**3. Check the file:**

```bash
uv run python -m pytest -q tests/test_community_benchmarks.py
```

**4. Share it.** Open a pull request that adds the file, or use the
[benchmark result form](https://github.com/KalarisLabs/research-agent-skills/issues/new?template=benchmark_result.yml).

## Rules

- Name the file `<skill>--<model>.json`, in lower case, with `-` for `:` or `/`. Use one file for each model.
- Send the file the tool wrote. Do not edit it, and do not leave out runs because the skill lost.
- Run on an unchanged copy of `main`. The tool records the commit, and marks it `-dirty` if skills, evals or the
  tool were changed, even if you committed the change.
- Run all tasks of the skill, with one model: do not use `--frontier`, `--limit`, `--canary`, `--heldout` or `--evals-root`.
- A run with more than 5% failed calls is not valid. Run it again; finished answers are cached.
- The file holds pass or fail for each task, not the model's answers or the text of errors. Look through it before you share it.

## How we use the results

Runs here are reported by volunteers, and we have not repeated them. We keep them apart from the numbers in
[`benchmarks/README.md`](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/README.md), and we do not
quote them as our own. A skill that loses gets an issue, so somebody can improve it.
