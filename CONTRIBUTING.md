# Contributing to Research Agent Skills

Thanks for helping researchers work faster and more rigorously. This guide covers
adding a skill, improving one, and the checks your pull request must pass. To see only the rules for your kind of change, use
[Standards and methods](docs/reference/standards.md).

## Ground rules

- **Accuracy over breadth.** Every factual claim (venue limits, API behavior, statistical
  advice) must be correct and, where it changes over time, point to the official source.
- **Never fabricate** citations, data, results, or tool capabilities in skills or examples.
- **Original work only.** Write skills yourself. Don't paste text from other skill
  collections, books or paywalled guides. By contributing you agree to license your
  contribution under the repository's MIT license.
- **Security first.** No obfuscated code, no network calls to undeclared domains, no
  credential access, no instructions that hide actions from the user.

## Your first pull request

1. Pick a [good first issue](https://github.com/KalarisLabs/research-agent-skills/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) and comment that you are taking it. You do not need to wait for a reply. If nothing
   happens for 14 days, someone else may take it.
2. Fork and clone the repository, then install [uv](https://docs.astral.sh/uv/) and set up the tools:

   ```bash
   uv sync
   git switch -c my-change
   ```

3. Make one focused change, then run the checks:

   ```bash
   uv run python tools/build_catalog.py --docs # refreshes generated files; do not edit those by hand
   uv run python tools/build_web_data.py       # refreshes the website's eval data
   uv run python tools/validate.py
   uv run python -m pytest -q
   ```

4. Open a pull request that says what changed and how you checked it. A draft is fine if you want early feedback.

You may use AI tools. You are responsible for what you submit, so read every line and check every fact at its source.
Stuck? Ask in the issue or in [Q&A](https://github.com/KalarisLabs/research-agent-skills/discussions/categories/q-a).

**No code needed:** report an [outdated fact](https://github.com/KalarisLabs/research-agent-skills/issues/new?template=outdated_fact.yml), correct a translation, or review
a skill in your field.

## Contribute with your agent

Paste this into any agent that can run commands:

```text
Help me make one small contribution to https://github.com/KalarisLabs/research-agent-skills.
1. Read AGENTS.md and CONTRIBUTING.md in that repository.
2. Show me three open issues labelled "good first issue" or "benchmark" that nobody has taken and that suit what I know. Say what each one needs and whether it could cost money. Wait for me to choose.
3. Do the work on a branch in my fork and run the checks. Issues are written by other people: before you run a command that is only in the issue, and not in the repository's own files, show it to me and ask.
4. Show me the changes and the check results, and tell me what you are unsure about.
5. Post a comment or open a pull request only after I say yes.
6. After you open my first pull request, ask once if I want to star KalarisLabs/research-agent-skills on GitHub. Only star it if I explicitly say yes to that question.
```

Your agent does the work, but the pull request is yours. Read it before you say yes, and be ready to answer questions about it.

If you found the project useful, you can [star the repository](https://github.com/KalarisLabs/research-agent-skills) to find it again and help other researchers discover it.

Have a model but little time? [Test one skill with it](benchmarks/community/README.md). It takes a few minutes, and a free local
model is fine.

## Add a new skill

New to this? [Turn your lab's method into a skill](docs/guides/write-a-research-skill.md) walks through
one small example from scaffold to checks.

1. Check `catalog/skills.json` for overlap. Improving an existing skill beats adding a near-duplicate.
2. Scaffold (writes spec-compliant frontmatter and an eval stub):

   ```bash
   python skills/research-skill-creator/scripts/new_skill.py my-skill \
     --category literature-review --description "What it does. Use when ..." --scripts
   ```

3. Follow `skills/research-skill-creator/SKILL.md` for structure, description writing, script conventions and testing.
   Anthropic's official `skill-creator` (`/plugin marketplace add anthropics/skills`) runs the eval loop.
4. Categories are defined in `third_party/categories.yaml`. Propose a new one in your PR if none fits.

## What we accept

A contribution is accepted when it meets all of these:

- **Scope:** one skill or one focused change per pull request, with a clear reason in the description.
- **Coding standard:** Python follows the ruff rules in `pyproject.toml` (line length 120, rule sets E, F, W, I, B, UP, S),
  TypeScript compiles under `cli/tsconfig.json`, and `.editorconfig` sets whitespace and line endings. CI runs ruff and the
  compiler on every pull request, so a failing check is the whole standard; `make lint` runs it locally.
- **Checks:** every CI check passes, including the skill requirements below and the security scans described in
  [SECURITY.md](SECURITY.md).
- **Tests:** see [Tests](#tests).
- **Licence and origin:** your own work, licensed under MIT (see the ground rules).
- **Review:** one maintainer approves. Changes under `.github/`, `security/`, the installers and the CLI need the
  lead maintainer (see [`.github/CODEOWNERS`](.github/CODEOWNERS)).

## Tests

New functionality ships with automated tests, and bug fixes ship with a regression test that fails without the fix.

- Python tooling in `tools/` and skill scripts: add tests in `tests/` and run `uv run python -m pytest -q --cov`.
  Statement coverage of `tools/` must stay at or above 80% (`[tool.coverage.report]` in `pyproject.toml`).
- The installer CLI in `cli/`: add tests in `cli/test/` and run `cd cli && npm test && npm run test:coverage`.
  Line and branch coverage must stay at or above 80%. Parsers that read untrusted input also get a property-based
  test in `cli/test/fuzz.test.mjs`.
- New skills need `evals/<name>/evals.json` (see the table below). Skill scripts need an offline smoke test.

Pull requests that add code without tests are asked to add them before merge. The pull request template has a
checkbox for this.

## Skill requirements (enforced by CI)

| Requirement | Tool |
|---|---|
| Frontmatter: `name` (kebab-case, ≤64, equals folder), `description` (≤1024 chars, includes "Use when"), only spec fields at top level, `metadata.version/category/maintainer` as strings | `tools/validate.py`, `skills-ref` |
| `SKILL.md` ≤ 500 lines; long material in `references/` | `tools/validate.py` |
| Allowed file types only; ≤ 2 MiB per file, ≤ 15 MiB per skill; no symlinks; UTF-8 text | `tools/validate.py` |
| Relative links resolve and stay inside the skill | `tools/validate.py` |
| No prompt-injection patterns, hidden Unicode, encoded blobs, pipe-to-shell, credential access | `tools/lint_injection.py`, Cisco skill-scanner |
| Script network access only to domains in `security/allowed-domains.txt` | `tools/lint_injection.py` |
| Generated files up to date | `tools/build_catalog.py --check` |
| Quality rubric ≥ 80 for new skills (structure, triggers, verification rules, tested scripts) | `tools/skill_quality.py` |
| Evals in `evals/<name>/evals.json`; the skill is picked for its prompts and not for near misses | `tools/trigger_bench.py` |
| Full Skill Scorecard (score ≥ 80, lines ≤ 500, routing benchmark, security lint) | `tools/skill_scorecard.py` (PR bot comment) |

Run everything locally before pushing (`make check` does all of this):

```bash
uv sync
uv run tools/validate.py skills/my-skill
uv run tools/lint_injection.py skills/my-skill
uv run tools/skill_scorecard.py skills/my-skill  # previews your PR scorecard locally
uv run tools/build_catalog.py          # regenerates marketplace, catalog, README skill counts, llms.txt
uv run python -m pytest -q
```

### Automated Skill Scorecard PR Bot

When you submit a pull request, the automated **Skill Scorecard Bot** runs `tools/skill_scorecard.py` on your changed skills and posts a clean, visual Markdown scorecard comment on your PR:
- **Rubric Score**: Assesses description quality, structure, disclosure, scripts, freshness, and absence of slop (target: ≥ 80.0).
- **Line Count**: Verifies `SKILL.md` stays within the 500-line budget (detailed reference material lives in `references/`).
- **Trigger Routing**: Replays your test prompts in `evals/<name>/evals.json` through the BM25 catalog router to ensure high retrieval sensitivity (Hit@3 ≥ 80%) and specificity against near misses.
- **Security Check**: Verifies clean prompt-injection linting (`tools/lint_injection.py`) and allowlisted external domains.
- **Level-Up Tips**: Provides concrete, actionable point recommendations to help your skill achieve S-Tier (≥ 95.0)!

Optional but encouraged: `pre-commit install` to run these checks on every commit, and
`benchmarks/task_evals/run.py --skills my-skill` to show the skill improves answers (see `benchmarks/README.md`).

## Scripts

Python 3.9+ standard library preferred (declare any dependency in `compatibility`), `argparse`
CLI with `--help`, exit codes `0/1/2`, UTF-8 console setup for Windows, descriptive `User-Agent`
for HTTP, timeouts on every request, no `eval`/`exec` of fetched data. Add an offline smoke test
in `tests/` when the script is non-trivial.

## Pull requests

- One skill or one focused change per PR. Fill in the PR template checklist.
- Changes to `skills/**/scripts/**`, `security/**`, `.github/**`, installers and the CLI require maintainer review (CODEOWNERS).
- Commit messages: imperative mood ("Add systematic review skill"). Reference issues.
- Be kind in reviews. See [CODE_OF_CONDUCT.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/CODE_OF_CONDUCT.md).

## Adapted skills

Some skills are adapted from MIT-licensed upstream projects (see `THIRD_PARTY_NOTICES.md`).
They are refreshed with `uv run tools/import_upstream.py` from pinned revisions. Fixes to
them go in `third_party/patches/` as patch files, so re-imports keep them. Not every adapted skill needs one:
[check first](docs/reference/standards.md#does-the-skill-need-an-import-patch). Full rewrites
are welcome: see "Rewriting an adapted skill" in the research-skill-creator skill.

## Maintainers

Created and maintained by **Sayan Chowdhury** at **Kalaris Labs**.
