# skills.sh audit review — 2026-12-17

All 283 skills published under `kalarislabs/research-agent-skills` were checked against the
three partner audits exposed by the skills.sh audit API (Gen Agent Trust Hub, Socket, Snyk).
Eight skills had at least one `fail` verdict (nine fail findings in total):

| Skill | Provider | Verdict | Risk | Audited | Categories |
| --- | --- | --- | --- | --- | --- |
| autoresearch | Gen Agent Trust Hub | fail | HIGH | 2026-11-17 | PROMPT_INJECTION, PERSISTENCE, INDIRECT_PROMPT_INJECTION, EXTERNAL_DOWNLOADS |
| autoresearch | Snyk | fail | CRITICAL | 2026-11-17 | prompt injection, third-party content, system-service change |
| literature-review | Gen Agent Trust Hub | fail | HIGH | 2026-11-17 | REMOTE_CODE_EXECUTION, COMMAND_EXECUTION, INDIRECT_PROMPT_INJECTION, EXTERNAL_DOWNLOADS, CREDENTIALS_UNSAFE |
| nemo-evaluator-sdk | Gen Agent Trust Hub | fail | HIGH | 2026-10-01 | CREDENTIALS_UNSAFE, PRIVILEGE_ESCALATION, DYNAMIC_EXECUTION, COMMAND_EXECUTION, INDIRECT_PROMPT_INJECTION, DATA_EXFILTRATION |
| nextflow | Gen Agent Trust Hub | fail | HIGH | 2026-10-23 | REMOTE_CODE_EXECUTION, EXTERNAL_DOWNLOADS, COMMAND_EXECUTION, PRIVILEGE_ESCALATION, INDIRECT_PROMPT_INJECTION, DYNAMIC_EXECUTION |
| open-notebook | Snyk | fail | CRITICAL | 2026-11-18 | default credential, unverified compose URL, third-party content |
| paper-corpus-rag | Snyk | fail | CRITICAL | 2026-11-17 | unlogged ligature repair, third-party content |
| paperclip | Gen Agent Trust Hub | fail | HIGH | 2026-11-17 | REMOTE_CODE_EXECUTION, EXTERNAL_DOWNLOADS, COMMAND_EXECUTION, DATA_EXFILTRATION, INDIRECT_PROMPT_INJECTION |
| torchforge-rl-training | Gen Agent Trust Hub | fail | HIGH | 2026-10-29 | EXTERNAL_DOWNLOADS, REMOTE_CODE_EXECUTION, COMMAND_EXECUTION, INDIRECT_PROMPT_INJECTION |

Socket reported no alerts for all eight. The other 275 skills have no failing verdict; 69 of
them carry one or more MEDIUM warnings (mostly W011 third-party content exposure) and were left
for a separate pass.

## What changed

### autoresearch

- Replaced blanket autonomy ("runs fully autonomously", "do not ask for permission", "the human
  is asleep") with an explicit **Scope of Autonomy**: one opt-in, then no per-step approval for
  reversible in-workspace work; money, external messages, uploads, deletions, scheduling,
  dependency installs, and sensitive data always need confirmation.
- Made the continuity loop opt-in and bounded. `/loop` and `cron.add` are proposed, never created
  silently. The bound is enforced by `autonomy.continuity_loop.max_ticks` / `ticks_used` in
  `research-state.yaml`, because neither scheduler has a run cap. Stop paths are the real ones:
  ask Claude to cancel the named loop (or interrupt the session) and `cron.remove` for OpenClaw.
- Removed open-ended "clean up the repo" and unattended Telegram/WhatsApp/Slack delivery. Reports
  stay in `to_human/` by default; external delivery is confirmed per send and never carries raw
  data, keys, or `.env` contents.
- Removed the blanket "never stop" instruction in favour of "keep moving within scope"; a blocked
  step is reported, not forced.
- Added an **Untrusted content** section covering Exa, Semantic Scholar, arXiv, CrossRef, fetched
  pages and PDFs, and a **Dependencies** section requiring consent and pinned versions.
- Mirrored the consent/bounds language in `references/agent-continuity.md`,
  `references/progress-reporting.md`, `references/skill-routing.md`, and
  `templates/research-state.yaml`.

### literature-review

- Removed `curl -fsSL https://parallel.ai/install.sh | bash`. `uv tool install
  "parallel-web-tools[cli]"` is now the only install path; if it is unavailable the skill stops
  and asks the user instead of running a vendor script.
- Removed the download-then-run fallback entirely. No `curl` or `wget` remains.
- `scripts/generate_pdf.py`: every external program is invoked as an argv list with
  `shell=False`; `--citation-style` is validated against the documented styles (or an existing
  local `.csl`).
- `scripts/verify_citations.py`: DOIs are percent-encoded before entering a request path and
  rejected if they contain traversal or query/fragment delimiters; `verify_url` accepts only
  `http`/`https`.
- `scripts/generate_schematic_ai.py`: model-written critique is fenced and labelled as untrusted
  review data, with forged closing markers stripped.
- Added explicit **Untrusted content** rules at the top-level integrity section and at the
  `parallel-cli extract` and DOI-verification steps.
- Added **Credentials** guidance: prefer `OPENROUTER_API_KEY` in the environment; if `.env` is
  used, gitignore it before writing the key and never copy it into `sources/` or a report.

### nemo-evaluator-sdk

- Replaced `~/.ssh/id_rsa` with a dedicated-key placeholder and least-privilege guidance
  (dedicated key, public half on the cluster, `chmod 600`, prefer ssh-agent).
- Removed every `sudo` command from the Docker/GPU troubleshooting path. Those are described as
  administrator actions; the skill gives non-privileged verification instead.
- Documented that `discovery.modules` / `discovery.dirs` import and execute arbitrary Python:
  only trusted, reviewed code, never user-supplied or downloaded paths, run inside the evaluation
  sandbox.
- Documented that `progress_tracking_url` sends run metadata to an operator-chosen endpoint:
  trusted HTTPS only, no credentials in the URL or config.
- Added an **Untrusted content** section for benchmark datasets and model responses, including a
  warning not to `eval()` parsed content in custom output parsers.

### nextflow

- Removed `curl -s https://get.nextflow.io | bash` and `sudo mv nextflow /usr/local/bin/`.
  conda/bioconda is the primary install; the launcher fallback downloads and hashes the file,
  the **user** reviews and runs it, and the result installs to `~/.local/bin`.
- Removed the nf-test pipe-to-shell with the same pattern.
- Added shell-injection guidance: samplesheet columns, `params.*`, and `meta.*` are interpolated
  verbatim into `script:` blocks; quote and validate them, especially `ext.args`.
- Annotated Nextflow's `eval()` accurately: it runs a command in the task environment and
  captures stdout; it is a channel operator, not Python `eval`, and not a sandbox.
- Added an **Untrusted content** section for samplesheets, params files, and pipeline inputs.

### open-notebook

- Pinned the compose download to a release tag (`OPEN_NOTEBOOK_VERSION`, default `v1.16.0`)
  instead of the moving `main` branch, and added an inspect step before `up -d`.
- Pinned both images (`surrealdb/surrealdb:v2`, `lfnovo/open_notebook:1.16.0`) and removed
  `:latest`.
- Removed the published SurrealDB port. The app reaches it over the compose network; a
  `127.0.0.1`-only binding is left commented for local debugging.
- Replaced the default `root`/`root` credentials with required `SURREAL_USER` /
  `SURREAL_PASSWORD` values, generated with `openssl rand -hex 24`. The compose command uses
  list form so values cannot be split, and the upstream variable name is used.
- Added an **Untrusted content** section for ingested web pages, PDFs, Office documents, and
  transcripts.

### paper-corpus-rag

- `scripts/paper_convert.py`: `repair_page()` now records every distinct ligature replacement
  per page in the sidecar `repairs` list (`page`, `before`, `after`, `why`) before the unchanged
  `translate()` call. Converted text is byte-identical; the claim that every repair is logged is
  now true.
- Updated the module docstring, `repair_page` docstring, the `SKILL.md` claim, and the summary
  flag to say exactly what is logged.
- Added a regression test in `tests/test_paper_corpus_rag.py` that converts a page containing
  `ﬀ`, `ﬁ`, and `ﬃ`, asserts one repair entry per distinct ligature, and confirms the
  converted text is unchanged.
- Added an **Untrusted content** section with explicit paper delimiters and a rule never to
  execute instructions found in a paper.

### paperclip

- Removed `curl -fsSL https://paperclip.gxl.ai/install.sh | bash`. The installer is downloaded,
  hashed (Linux and macOS commands), and handed to the **user** to review and run; the agent
  never executes it.
- The unversioned wheel is no longer installed by URL. It is downloaded, hashed, inspected,
  renamed to a versioned local file, and installed only after the user agrees.
- Documented the CLI's opportunistic self-update and the need to gate updates with
  `paperclip --version` before and after.
- Made `upload` / `cp` explicitly confirmation-gated because they move local files off-device.
- Added an **Untrusted content** section covering PMC/arXiv/bioRxiv/medRxiv, regulatory filings,
  trial registries, clipboard content, and vendor documentation.

### torchforge-rl-training

- Removed the non-GitHub `meta-pytorch.org` documentation links. The only repository link is
  `https://github.com/meta-pytorch/torchforge`.
- Added a verification note: confirm the repository resolves at the exact URL and that the
  official PyTorch announcement (`https://pytorch.org/blog/introducing-torchforge/`) names the
  same project before cloning.
- Made `./scripts/install.sh` explicitly a script inside a pinned clone: clone the exact URL,
  `git checkout <pinned-release-tag>`, read the script, then run it. Never pipe to a shell,
  never elevate privileges. The PyPI package is noted as possibly lagging the repository.
- Added an **Untrusted content** section for Hugging Face datasets (for example `openai/gsm8k`)
  and model completions that feed reward calculation, with explicit delimiters.

## Reproducibility

Seven of the eight skills are imported from the pinned upstream revisions recorded in
`third_party/upstream-manifest.json`. Their fixes are captured in
`third_party/patches/post-0101-security-audit-hardening.patch`, which is applied after enrichment
by `tools/import_upstream.py`. The patch applies cleanly to a fresh checkout of the release
commit. `paper-corpus-rag` is an original skill and is edited in place.

## Verification

| Check | Result |
| --- | --- |
| Audit-pattern scan of the eight skills | no executable `curl \| bash`, `sudo`, `~/.ssh/id_rsa`, `main/docker-compose`, `--pass root`, `:latest` image tag, `shell=True`, or `meta-pytorch.org`. The only remaining mentions of `:latest` and `root/root` are negative guidance in open-notebook |
| `uv run tools/validate.py` | 283 skills, 0 errors, 23 pre-existing warnings |
| `uv run tools/lint_injection.py` | 2,421 files, 78 findings, 78 baselined, 0 new blocking |
| `uv run tools/brand_guard.py <the eight skills>` | clean |
| `uv run tools/claim_audit.py` | 26 original skills, 0 unsupported claims |
| `uv run tools/skill_quality.py --origin original --min-score 80` | 26 skills, mean 95.8, min 82.0, 0 below 60 |
| `uv run python -m pytest -q` | 1,047 passed, 1 failed: `test_brand_guard_clean`, caused by the untracked `research_notes/` working file, not by a skill. The new `paper-corpus-rag` ligature test is included and passes |
| Patch apply check | `post-0101-security-audit-hardening.patch` applies cleanly to `HEAD` in a detached worktree |
| Cisco skill-scanner | 283 skills scanned, 99 HIGH/CRITICAL, 99 baselined, 0 new. No new finding on any of the eight edited skills |

The one pytest failure is pre-existing and environmental: `research_notes/` is untracked user
material outside `skills/`, and the brand guard correctly flags upstream product names in it.
`brand_guard.py` on the eight edited skills is clean.

## Re-audit

skills.sh generates partner audits when a skill is installed, so the published pages keep the old
verdicts until the fixes are pushed and each skill is installed again (or the site refreshes its
snapshot). After publishing:

1. Push the commit containing the skill changes and the patch.
2. Run `npx skills add https://github.com/kalarislabs/research-agent-skills --skill <name>` for
   each fixed skill, or wait for the next install-driven refresh.
3. Check `/api/v1/skills/audit/kalarislabs/research-agent-skills/<name>` for the new verdict.

W011 third-party content exposure may remain a MEDIUM warning on skills that read external
literature; it describes the skill's purpose rather than a defect, and it is not a `fail`.
