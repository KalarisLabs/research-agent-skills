<div align="center">

<img src="PUBLIC/research-agent-skills-banner.webp" alt="Research Agent Skills: open-source agent skills for scientific research by Kalaris Labs" width="100%" />

# Research Agent Skills: AI agent skills for scientific research

### Turn your AI agents into academic researchers and co-scientists

**Agent skills that help AI coding agents do real research work: find and verify papers, write grant proposals and papers, run statistics, and get through ethics review.**

**Works with**

<table>
<tr>
<td align="center" width="96"><img src="PUBLIC/harnesses/claude.svg" width="32" height="32" alt="Claude Code logo" /><br /><sub><b>Claude Code</b></sub></td>
<td align="center" width="96"><picture><source media="(prefers-color-scheme: dark)" srcset="PUBLIC/harnesses/codex-dark.svg" /><img src="PUBLIC/harnesses/codex-light.svg" width="32" height="32" alt="OpenAI Codex logo" /></picture><br /><sub><b>Codex</b></sub></td>
<td align="center" width="96"><picture><source media="(prefers-color-scheme: dark)" srcset="PUBLIC/harnesses/cursor-dark.svg" /><img src="PUBLIC/harnesses/cursor-light.svg" width="32" height="32" alt="Cursor logo" /></picture><br /><sub><b>Cursor</b></sub></td>
<td align="center" width="96"><img src="PUBLIC/harnesses/gemini.svg" width="32" height="32" alt="Gemini CLI logo" /><br /><sub><b>Gemini CLI</b></sub></td>
<td align="center" width="96"><picture><source media="(prefers-color-scheme: dark)" srcset="PUBLIC/harnesses/copilot-dark.svg" /><img src="PUBLIC/harnesses/copilot-light.svg" width="32" height="32" alt="GitHub Copilot logo" /></picture><br /><sub><b>GitHub Copilot</b></sub></td>
<td align="center" width="96"><picture><source media="(prefers-color-scheme: dark)" srcset="PUBLIC/harnesses/opencode-dark.svg" /><img src="PUBLIC/harnesses/opencode-light.svg" width="32" height="32" alt="OpenCode logo" /></picture><br /><sub><b>OpenCode</b></sub></td>
<td align="center" width="96"><picture><source media="(prefers-color-scheme: dark)" srcset="PUBLIC/harnesses/windsurf-dark.svg" /><img src="PUBLIC/harnesses/windsurf-light.svg" width="32" height="32" alt="Windsurf logo" /></picture><br /><sub><b>Windsurf</b></sub></td>
</tr>
</table>

<sub>and any other agent that reads the open <a href="https://agentskills.io">Agent Skills</a> format</sub>

**Install in any agent with one command**

```bash
npx skills add kalarislabs/research-agent-skills
```

[![Skills](https://img.shields.io/badge/skills-250-165d74)](#skill-catalog-find-a-skill-for-your-research-stage-or-field)
[![Version 2.0.0](https://img.shields.io/badge/version-2.0.0-165d74)](RELEASE_NOTES/v2.0.0.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-165d74)](LICENSE)
[![Validate](https://github.com/KalarisLabs/research-agent-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/KalarisLabs/research-agent-skills/actions/workflows/validate.yml)
[![Skill security](https://github.com/KalarisLabs/research-agent-skills/actions/workflows/skill-security.yml/badge.svg)](https://github.com/KalarisLabs/research-agent-skills/actions/workflows/skill-security.yml)
[![GitHub stars](https://img.shields.io/github/stars/KalarisLabs/research-agent-skills?style=flat&logo=github&label=stars&color=165d74)](https://github.com/KalarisLabs/research-agent-skills/stargazers)
[![skills.sh installs](https://img.shields.io/endpoint?url=https%3A%2F%2Fskills.sh%2Fapi%2Fbadge%2Fkalarislabs%2Fresearch-agent-skills&label=skills.sh%20installs&color=165d74)](https://skills.sh/kalarislabs/research-agent-skills)
[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/KalarisLabs/research-agent-skills/badge)](https://securityscorecards.dev/viewer/?uri=github.com/KalarisLabs/research-agent-skills)

[Browse all skills](https://skills.kalarislabs.com) · [Install](#how-to-install-in-under-a-minute) · [Release notes 2.0](RELEASE_NOTES/v2.0.0.md) · [FAQ](#faq) · [Docs](https://docs.kalarislabs.com/research-agent-skills)

</div>

**<!-- count -->250+<!-- /count --> free, open-source agent skills** for Claude Code, OpenAI Codex, Cursor, Gemini CLI, GitHub
Copilot, OpenCode, Windsurf and other tools that read the open [Agent Skills](https://agentskills.io) format. A skill is a
folder with step-by-step instructions, reference notes and small tested scripts. Your AI agent opens a skill only when
your task needs it. Maintained by [Kalaris Labs](https://github.com/KalarisLabs), released under the MIT license.

You do not need to be a software engineer. If you can ask your agent a question in plain English, you can use these skills.

### What your agent can do with these skills

With the skills installed, your agent works like a careful research assistant that checks its own work. It is strongest at:

- **Finding and checking the literature.** Searching PubMed, arXiv, OpenAlex and other databases, running systematic reviews, and confirming that every citation is real.
- **Writing grant and research proposals.** NIH, NSF, ERC, fellowships, thesis proposals and compute or telescope time, built around each funder's current rules.
- **Planning studies.** Power analysis, preregistration, ethics (IRB) applications and data management plans.
- **Analysing data honestly.** Statistics with assumption checks, mixed models, Bayesian workflows, causal inference, meta-analysis and field-specific tools for biology, chemistry, medicine, physics and machine learning.
- **Writing papers for the right venue.** Research articles, registered reports, data and software papers, reviews, perspectives and policy briefs, with the reporting guideline your field expects.
- **Getting through review.** Pre-submission checks, responses to reviewers, and replication packages that other people can rerun.

## Contents

- [What problems does it solve?](#what-problems-does-it-solve)
- [Who is it for?](#who-is-it-for)
- [What can I ask my AI agent to do?](#what-can-i-ask-my-ai-agent-to-do)
- [How to install in under a minute](#how-to-install-in-under-a-minute)
- [How does it avoid made-up citations and numbers?](#how-does-it-avoid-made-up-citations-and-numbers)
- [Skill catalog: find a skill for your research stage or field](#skill-catalog-find-a-skill-for-your-research-stage-or-field)
- [Measured results](#measured-results)
- [Case study: a whole-brain simulation paper](#case-study-a-whole-brain-simulation-paper)
- [Upgrading to 2.0](#upgrading-to-20)
- [In other languages](#in-other-languages)
- [FAQ](#faq)
- [Documentation and community](#documentation-and-community) · [Security](#security) · [Contributing](#contributing) · [Cite this project](#cite-this-project) · [License](#license)

## What problems does it solve?

A general-purpose AI agent is fast but careless with science. These are the failures researchers report most, and what
the skills do about each.

| The problem | What the skills do |
|---|---|
| **Citations that do not exist** | [`citation-verification`](https://skills.kalarislabs.com/skills/citation-verification) looks up every reference in Crossref, DataCite, OpenAlex and arXiv, and flags missing, mismatched and retracted papers. |
| **Wrong page limits, fees and deadlines** | Skills keep time-sensitive facts in dated files with a source and an exact quote. A weekly check confirms the quote is still on the funder or journal page. |
| **Statistics reported without checks** | Scripts recompute p-values, test model assumptions and refuse to report a fit that failed its diagnostics. |
| **Text that reads as AI-generated** | [`unslop-academic-writing`](https://skills.kalarislabs.com/skills/unslop-academic-writing) finds stock phrasing and empty emphasis and rewrites toward specific prose in your own voice. |
| **Skipped compliance steps** | Skills for ethics applications, data management plans, reporting guidelines and replication packages work from checklists you can inspect. |
| **The agent picks the wrong method** | Each skill says when it applies and when it does not, and names the better skill for near misses. |

What it does not do: it does not run your experiments, submit anything for you, or replace your judgement. You stay the
author and you are responsible for every claim.

## Who is it for?

| You are | Good first skills |
|---|---|
| **A PhD or master's student** writing a thesis or first paper | [`thesis-proposal`](https://skills.kalarislabs.com/skills/thesis-proposal), [`scientific-writing`](https://skills.kalarislabs.com/skills/scientific-writing), [`literature-review`](https://skills.kalarislabs.com/skills/literature-review), [`apa7`](https://skills.kalarislabs.com/skills/apa7) · [Thesis guide](docs/guides/thesis-and-dissertation.md) |
| **A postdoc** moving from data to a paper and a fellowship | [`fellowship-applications`](https://skills.kalarislabs.com/skills/fellowship-applications), [`statistical-analysis`](https://skills.kalarislabs.com/skills/statistical-analysis), [`replication-package`](https://skills.kalarislabs.com/skills/replication-package) |
| **A faculty member or PI** writing grants and managing a group | [`research-grants`](https://skills.kalarislabs.com/skills/research-grants), [`funder-opportunity-search`](https://skills.kalarislabs.com/skills/funder-opportunity-search), [`data-management-sharing-plan`](https://skills.kalarislabs.com/skills/data-management-sharing-plan), [`peer-review`](https://skills.kalarislabs.com/skills/peer-review) |
| **Research staff** (lab managers, data managers, librarians, research software engineers) | [`dataset-deposit`](https://skills.kalarislabs.com/skills/dataset-deposit), [`environment-capture`](https://skills.kalarislabs.com/skills/environment-capture), [`reference-manager-interop`](https://skills.kalarislabs.com/skills/reference-manager-interop), [`hpc-slurm`](https://skills.kalarislabs.com/skills/hpc-slurm) |
| **Running a systematic review or meta-analysis** | [`systematic-review-prisma`](https://skills.kalarislabs.com/skills/systematic-review-prisma), [`meta-analysis`](https://skills.kalarislabs.com/skills/meta-analysis), [`citation-verification`](https://skills.kalarislabs.com/skills/citation-verification) · [Review guide](docs/guides/systematic-review.md) |
| **A machine-learning researcher** | [`ml-paper-writing`](https://skills.kalarislabs.com/skills/ml-paper-writing), [`arxiv-submission`](https://skills.kalarislabs.com/skills/arxiv-submission), [`evaluating-llms-harness`](https://skills.kalarislabs.com/skills/evaluating-llms-harness) |

## What can I ask my AI agent to do?

The skills cover the whole research lifecycle. Once they are installed, ask in plain language. The agent picks the skill.

| Stage | Example prompt | Skills that help |
|---|---|---|
| **Funding and proposals** | "Find open funding calls that fit this project summary and list the deadlines you checked." | [`funder-opportunity-search`](https://skills.kalarislabs.com/skills/funder-opportunity-search), [`research-grants`](https://skills.kalarislabs.com/skills/research-grants), [`fellowship-applications`](https://skills.kalarislabs.com/skills/fellowship-applications), [`data-management-sharing-plan`](https://skills.kalarislabs.com/skills/data-management-sharing-plan), [`resource-allocation-proposals`](https://skills.kalarislabs.com/skills/resource-allocation-proposals) |
| **Ethics and compliance** | "Draft the ethics application and a plain-language consent form for my interview study." | [`irb-ethics-application`](https://skills.kalarislabs.com/skills/irb-ethics-application), [`deidentification-anonymization`](https://skills.kalarislabs.com/skills/deidentification-anonymization), [`reporting-guidelines-checker`](https://skills.kalarislabs.com/skills/reporting-guidelines-checker) |
| **Question and literature** | "Has this idea been done before? Search papers, grants and trial registries." | [`novelty-prior-art-check`](https://skills.kalarislabs.com/skills/novelty-prior-art-check), [`hypothesis-generation`](https://skills.kalarislabs.com/skills/hypothesis-generation), [`paper-lookup`](https://skills.kalarislabs.com/skills/paper-lookup), [`literature-review`](https://skills.kalarislabs.com/skills/literature-review) |
| **Study design and statistics** | "Size the sample for this experiment, then write the preregistration." | [`experimental-design`](https://skills.kalarislabs.com/skills/experimental-design), [`statistical-power`](https://skills.kalarislabs.com/skills/statistical-power), [`preregistration-osf`](https://skills.kalarislabs.com/skills/preregistration-osf), [`registered-reports`](https://skills.kalarislabs.com/skills/registered-reports), [`mixed-effects-models`](https://skills.kalarislabs.com/skills/mixed-effects-models), [`meta-analysis`](https://skills.kalarislabs.com/skills/meta-analysis), [`bayesian-workflow-stan`](https://skills.kalarislabs.com/skills/bayesian-workflow-stan), [`causal-inference-panel`](https://skills.kalarislabs.com/skills/causal-inference-panel), [`qualitative-coding`](https://skills.kalarislabs.com/skills/qualitative-coding) |
| **Data and reproducibility** | "Package my code and data so a journal editor can rerun the results." | [`replication-package`](https://skills.kalarislabs.com/skills/replication-package), [`environment-capture`](https://skills.kalarislabs.com/skills/environment-capture), [`dataset-deposit`](https://skills.kalarislabs.com/skills/dataset-deposit), [`hpc-slurm`](https://skills.kalarislabs.com/skills/hpc-slurm), [`r-tidyverse-analysis`](https://skills.kalarislabs.com/skills/r-tidyverse-analysis), [`interview-transcription-diarization`](https://skills.kalarislabs.com/skills/interview-transcription-diarization) |
| **Writing** | "Draft the Results section from `results/` and the figures in `figs/`, then remove AI-sounding phrasing." | [`scientific-writing`](https://skills.kalarislabs.com/skills/scientific-writing), [`thesis-proposal`](https://skills.kalarislabs.com/skills/thesis-proposal), [`data-and-software-papers`](https://skills.kalarislabs.com/skills/data-and-software-papers), [`policy-brief`](https://skills.kalarislabs.com/skills/policy-brief), [`perspective-and-commentary`](https://skills.kalarislabs.com/skills/perspective-and-commentary), [`unslop-academic-writing`](https://skills.kalarislabs.com/skills/unslop-academic-writing) |
| **Review and integrity** | "Check every reference in `refs.bib` and the statistics in my manuscript." | [`citation-verification`](https://skills.kalarislabs.com/skills/citation-verification), [`statistical-consistency-check`](https://skills.kalarislabs.com/skills/statistical-consistency-check), [`bibtex-hygiene`](https://skills.kalarislabs.com/skills/bibtex-hygiene), [`peer-review`](https://skills.kalarislabs.com/skills/peer-review) |
| **Submission and revision** | "Reformat this manuscript for Cell, then write point-by-point replies to the three reviewers." | [`venue-templates`](https://skills.kalarislabs.com/skills/venue-templates), [`cover-letter-to-editor`](https://skills.kalarislabs.com/skills/cover-letter-to-editor), [`arxiv-submission`](https://skills.kalarislabs.com/skills/arxiv-submission), [`rebuttal-and-response-to-reviewers`](https://skills.kalarislabs.com/skills/rebuttal-and-response-to-reviewers) |
| **Formal mathematics** | "Formalize this lemma in Lean 4 and tell me whether it really builds." | [`lean4-formalization`](https://skills.kalarislabs.com/skills/lean4-formalization) |

More example prompts:

```text
"Run a PRISMA 2020 systematic review on exercise and depression: search strings, deduplication, flow diagram."
"Analyze this single-cell RNA-seq dataset with scanpy and write the methods section."
"Build a citation graph of my Zotero library and find the papers that bridge the two clusters."
"Check my LaTeX source before I upload it to arXiv."
```

## How to install in under a minute

You need [Node.js](https://nodejs.org) 18 or newer. No account is needed. Run this in your project folder:

```bash
npx skills add KalarisLabs/research-agent-skills
```

A menu opens. Pick the skills you want and the agent you use. [skills.sh](https://skills.sh/kalarislabs/research-agent-skills)
is an open command-line tool that copies skill folders from this GitHub repository into your agent's skills folder.

**Install for a specific agent**

| Agent | Command |
|---|---|
| **Claude Code** | `npx skills add KalarisLabs/research-agent-skills --agent claude-code` or, inside Claude Code, `/plugin marketplace add KalarisLabs/research-agent-skills` |
| **OpenAI Codex** | `npx skills add KalarisLabs/research-agent-skills --agent codex` |
| **Cursor** | `npx skills add KalarisLabs/research-agent-skills --agent cursor` |
| **Gemini CLI** | `npx skills add KalarisLabs/research-agent-skills --agent gemini-cli` |
| **GitHub Copilot** | `npx skills add KalarisLabs/research-agent-skills --agent github-copilot` |
| **OpenCode, Windsurf and others** | Run the plain command above and choose your agent in the menu. |

**Common options**

| I want to | Add this |
|---|---|
| See every skill before choosing | `--list` |
| Install specific skills | `--skill citation-verification apa7` |
| Install everything (puts all skill descriptions in your agent's context, so choose carefully) | `--all` |
| Install for all my projects, not just this one | `--global` |
| Update later | run `npx skills update` |

**Or let your agent do it.** Paste this into your agent:

```text
Use the skills in "https://github.com/kalarislabs/research-agent-skills" that are relevant to the current task. Run `npx skills add "https://github.com/kalarislabs/research-agent-skills"` and select the relevant skills, then follow their instructions.
```

**Other ways to install**

| Method | Command |
|---|---|
| Python (no Node.js) | `uvx research-agent-skills install citation-verification` or `pip install research-agent-skills`, then `research-agent-skills install --bundle research-essentials` |
| Field bundles in Claude Code | `/plugin install biology-research@research-agent-skills` (bundles: `research-essentials`, `ml-research`, `ai-research`, `biology-research`, `chemistry-research`, `medicine-research`, `physics-research`) |
| GitHub CLI | `gh skill install KalarisLabs/research-agent-skills` |
| macOS or Linux, checksum-verified | `curl -fsSL https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/install.sh \| sh` |
| Windows, checksum-verified | `irm https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/install.ps1 \| iex` |
| Any other tool that reads skills | Copy `skills/<name>/` into its skills folder (often `.agents/skills/`) |

Full guide: [Installation](docs/getting-started/installation.md). There is no `research-agent-skills` package on the npm
registry. `npx skills` is the skills.sh tool, and any npm package that claims to be this project is not ours.

Skills with scripts need Python 3.9 or newer. The optional Python installer needs 3.11 or newer. Tool permissions and some skill metadata can differ between agents.

## How does it avoid made-up citations and numbers?

AI models write fluent text even when they are guessing. The skills do not ask the agent to "be careful". They change
how the work is done:

1. **Look it up, do not remember it.** Each skill lists the facts it must check (a page limit, a deadline, a guideline
   item, a DOI) and says where to check them. A weak guess is not allowed to stand in for a lookup.
2. **Use a script for anything checkable.** Reference lookups, p-value recomputation, word and page counts, metadata
   checks and file checks are small Python scripts. They give the same answer every time.
3. **Say "unverified" when a check fails.** If a source cannot be reached, the skill must write `[UNVERIFIED: reason]`
   and carry on. It must never fill the gap with a plausible value.
4. **Stop at a gate.** Each skill ends with a verification step that has to pass before the work counts as done.
5. **Show the evidence.** The output lists each claim with its source and a status (verified, unverified, missing),
   plus a "Not checked" list, so you can see what was and was not confirmed.
6. **Keep facts fresh.** Time-sensitive facts live in dated files with a source link and an exact quote. A weekly job
   downloads the source and reports when the quote has changed.

These rules are written down in the [skill standard](docs/maintainers/skill-standard.md). The 47 skills new in 2.0 and ten
rewritten ones follow it. Older skills are being brought up to it over time, so check the output of any skill that
is not yet on the standard.

The checks have limits. A script can confirm that a DOI exists and matches the title, but it cannot tell whether the
paper supports the sentence you cite it for. Read the sources that matter to your argument.

<details>
<summary><b>How it works, in one picture</b></summary>

```mermaid
flowchart LR
    A["You ask:<br/>'Check every reference in refs.bib'"] --> B["Your agent<br/>(Claude Code, Codex, Cursor...)"]
    B -- "reads short skill descriptions" --> C{"Which skill fits?"}
    C -- "loads only that one" --> D["citation-verification<br/>SKILL.md + scripts"]
    D -- "queries" --> E[("Crossref, DataCite, OpenAlex, arXiv")]
    E --> F["Report: verified,<br/>mismatched, not found, retracted"]
```

Installed skills cost almost nothing until used: the agent sees one short description per skill and opens the full
playbook only for the task at hand.

</details>

## Skill catalog: find a skill for your research stage or field

Browse and search every skill, with install commands, at **[skills.kalarislabs.com](https://skills.kalarislabs.com)**.
Each skill also has a page in the [documentation](https://docs.kalarislabs.com/research-agent-skills).

### By field

| Field | Example skills | Full list |
|---|---|---|
| Bioinformatics and genomics | [`scanpy`](skills/scanpy/SKILL.md), [`scvi-tools`](skills/scvi-tools/SKILL.md), [`pydeseq2`](skills/pydeseq2/SKILL.md) | [Life sciences](catalog/lists/life-sciences.txt) |
| Chemistry, materials and drug discovery | [`rdkit`](skills/rdkit/SKILL.md), [`deepchem`](skills/deepchem/SKILL.md), [`pymatgen`](skills/pymatgen/SKILL.md) | [Chemistry and drug discovery](catalog/lists/chemistry-and-drug-discovery.txt) |
| Clinical, biomedical and health research | [`pydicom`](skills/pydicom/SKILL.md), [`pyhealth`](skills/pyhealth/SKILL.md), [`clinical-reports`](skills/clinical-reports/SKILL.md) | [Clinical and health](catalog/lists/clinical-and-health.txt) |
| Physics, astronomy and earth science | [`astropy`](skills/astropy/SKILL.md), [`qiskit`](skills/qiskit/SKILL.md), [`geomaster`](skills/geomaster/SKILL.md) | [Physical sciences](catalog/lists/physical-sciences.txt) |
| Psychology and social science | [`apa7`](skills/apa7/SKILL.md), [`qualitative-coding`](skills/qualitative-coding/SKILL.md), [`mixed-effects-models`](skills/mixed-effects-models/SKILL.md) | [Research essentials](catalog/lists/research-essentials.txt) |
| AI and machine learning research | [`ml-paper-writing`](skills/ml-paper-writing/SKILL.md), [`pytorch-fsdp2`](skills/pytorch-fsdp2/SKILL.md), [`evaluating-llms-harness`](skills/evaluating-llms-harness/SKILL.md) | [ML training](catalog/lists/ml-training.txt) |
| Mathematics | [`lean4-formalization`](skills/lean4-formalization/SKILL.md), [`sympy`](skills/sympy/SKILL.md) | [Mathematics and formal methods](catalog/lists/mathematics-and-formal-methods.txt) |

More: [skills by field](docs/guides/by-field.md).

### Journals and venues covered

Nature and Nature Portfolio, Science, Cell Press, PLOS, IEEE, ACM, Elsevier, Springer LNCS, APA 7th edition, arXiv, and
the machine-learning conferences NeurIPS, ICML, ICLR, ACL, AAAI and COLM, plus systems venues (OSDI, NSDI, ASPLOS, SOSP),
NIH and NSF grants, posters and slides. Skills tell the agent to read the current author guidelines before formatting.

### Every skill, by category

The list below is generated from [`catalog/skills.json`](catalog/skills.json). The [documentation directory](docs/skills/) has a page per skill.

<!-- catalog:start -->

<details><summary><b>research-writing</b> (23) · Scientific and research paper writing, grants, peer review, critical appraisal</summary>

| Skill | What it does |
|---|---|
| [`abstract-and-title`](skills/abstract-and-title/SKILL.md) | Write, cut or convert a paper's abstract (unstructured, or structured with Background/Methods/Results/Conclusions headings), candidate titles, keywords, Elsevi… |
| [`cover-letter-to-editor`](skills/cover-letter-to-editor/SKILL.md) | Write journal submission cover letters, presubmission inquiries, transfer requests, and reviewer suggestion or exclusion lists that help a manuscript get past… |
| [`data-and-software-papers`](skills/data-and-software-papers/SKILL.md) | Write a data descriptor (Scientific Data style) or a software paper (JOSS style) so that every file name, checksum, version and claim of use comes from the rep… |
| [`data-management-sharing-plan`](skills/data-management-sharing-plan/SKILL.md) | Prepares a funder data management and sharing plan (NIH 2026 format page; NSF Research.gov DMSP tool; guidance for other funders) from the project's real data… |
| [`fellowship-applications`](skills/fellowship-applications/SKILL.md) | Helps a student or early-career researcher prepare fellowship and career-award applications (NIH F and K awards, NSF GRFP, MSCA Postdoctoral Fellowships, HFSP,… |
| [`funder-opportunity-search`](skills/funder-opportunity-search/SKILL.md) | Finds and shortlists funding opportunities for a research project from public sources (Grants.gov, plus NIH RePORTER and NSF Awards to see what a funder has pa… |
| [`hci-paper-writing`](skills/hci-paper-writing/SKILL.md) | Plan and check a human-computer interaction paper for CHI, CSCW, UIST or similar ACM venues. |
| [`markdown-mermaid-writing`](skills/markdown-mermaid-writing/SKILL.md) | Writes scientific documents and documentation as markdown with embedded Mermaid diagrams as the canonical, git-diffable source format. |
| [`ml-paper-writing`](skills/ml-paper-writing/SKILL.md) | Help authors plan, draft and check machine-learning papers for NeurIPS, ICML, ICLR, ACL/ARR and AAAI. |
| [`peer-review`](skills/peer-review/SKILL.md) | Prepare evidence-bounded, constructive peer-review drafts and structured manuscript assessments. |
| [`perspective-and-commentary`](skills/perspective-and-commentary/SKILL.md) | Write a perspective, commentary, opinion piece, editorial, correspondence or ML position paper as an argument map in which every factual premise has a verified… |
| [`policy-brief`](skills/policy-brief/SKILL.md) | Turn research evidence into a policy brief, white paper summary, executive summary or technical report for non-academic readers (policymakers, funders, industr… |
| [`qualitative-coding`](skills/qualitative-coding/SKILL.md) | Code qualitative data (interview and focus-group transcripts, open survey answers) with a written codebook, verify that every quoted excerpt really occurs verb… |
| [`rebuttal-and-response-to-reviewers`](skills/rebuttal-and-response-to-reviewers/SKILL.md) | Answer the criticisms an author received on their own submitted manuscript - point-by-point responses for a journal revise-and-resubmit, conference rebuttals u… |
| [`registered-reports`](skills/registered-reports/SKILL.md) | Prepare a Registered Report protocol or results paper with a checked study design table linking question, hypothesis, sampling plan, analysis plan, interpretat… |
| [`research-grants`](skills/research-grants/SKILL.md) | Router for research proposals to any funder (NIH, NSF, ERC, Horizon Europe, MSCA, UKRI, Wellcome, DOE, DARPA, foundations, industry). |
| [`resource-allocation-proposals`](skills/resource-allocation-proposals/SKILL.md) | Writes and checks proposals for shared research resources (HPC allocations such as ACCESS, NERSC, INCITE, EuroHPC; telescope time such as ESO, ALMA, HST/JWST;… |
| [`scientific-critical-thinking`](skills/scientific-critical-thinking/SKILL.md) | Evaluate scientific claims and evidence quality. |
| [`scientific-writing`](skills/scientific-writing/SKILL.md) | Draft, revise, and audit scientific manuscripts with explicit evidence provenance, reporting-guideline coverage (CONSORT, STROBE, PRISMA-ScR, CARE, SPIRIT and… |
| [`statistical-consistency-check`](skills/statistical-consistency-check/SKILL.md) | Audits a manuscript's reported statistics for internal consistency - recomputes p-values from t, F, chi-square, z and r results with statcheck-style rounding r… |
| [`systems-paper-writing`](skills/systems-paper-writing/SKILL.md) | Plan, draft and check a systems paper (OSDI, SOSP, NSDI, ASPLOS, EuroSys) with page budgets per section, paragraph-level blueprints, writing patterns, an evalu… |
| [`thesis-proposal`](skills/thesis-proposal/SKILL.md) | Helps a graduate student structure and check a thesis or dissertation proposal (prospectus, candidacy or qualifying-exam document, thesis-by-publication plan)… |
| [`unslop-academic-writing`](skills/unslop-academic-writing/SKILL.md) | Remove AI slop from research writing so papers, theses, grant proposals, reviews and rebuttals read as written by a careful human expert. |

</details>

<details><summary><b>journal-formats</b> (11) · Journal, conference and venue formatting: LaTeX templates, submission checklists</summary>

| Skill | What it does |
|---|---|
| [`acm-sigconf`](skills/acm-sigconf/SKILL.md) | Format ACM conference papers and journal articles with the acmart LaTeX class (sigconf, sigplan, acmsmall, acmlarge, acmtog, manuscript/review/anonymous modes)… |
| [`apa7`](skills/apa7/SKILL.md) | Format papers, theses and references in APA Style 7th edition for psychology, education, social sciences, nursing and business, covering student vs professiona… |
| [`arxiv-submission`](skills/arxiv-submission/SKILL.md) | Prepare a LaTeX paper's source for upload to arXiv and check it with a preflight script before the user submits, covering .bbl/.bib handling, figure formats, c… |
| [`cell-press`](skills/cell-press/SKILL.md) | Prepare manuscripts for Cell Press journals (Cell, Molecular Cell, Neuron, Immunity, Cell Reports, Cell Systems, iScience, Cell Metabolism, Current Biology and… |
| [`elsevier-cas`](skills/elsevier-cas/SKILL.md) | Prepare submissions to Elsevier journals (including The Lancet family style notes, Cell-independent Elsevier titles, and thousands of society journals) using t… |
| [`ieee-transactions`](skills/ieee-transactions/SKILL.md) | Format and submit papers to IEEE journals (Transactions, Journals, Letters, IEEE Access) and IEEE conferences using the IEEEtran LaTeX class or Word templates,… |
| [`nature-portfolio`](skills/nature-portfolio/SKILL.md) | Prepare manuscripts for Nature and Nature Portfolio journals (Nature, Nature Communications, Nature Methods, Nature Biotechnology, Scientific Reports and other… |
| [`plos`](skills/plos/SKILL.md) | Prepare manuscripts for PLOS journals (PLOS ONE, PLOS Biology, PLOS Computational Biology, PLOS Genetics, PLOS Medicine, PLOS Pathogens, PLOS Neglected Tropica… |
| [`science-aaas`](skills/science-aaas/SKILL.md) | Prepare manuscripts for Science and the Science family of journals (Science, Science Advances, Science Translational Medicine, Science Robotics, Science Immuno… |
| [`springer-lncs`](skills/springer-lncs/SKILL.md) | Format papers for Springer Lecture Notes in Computer Science (LNCS) and related proceedings series (LNAI, LNBI, CCIS) and Springer Nature journals using the ll… |
| [`venue-templates`](skills/venue-templates/SKILL.md) | Prepare journal manuscripts, conference papers, research posters, and grant documents using venue-specific formatting guidance and bundled LaTeX scaffolds. |

</details>

<details><summary><b>literature-review</b> (17) · Literature search, systematic reviews, citation management and reference managers</summary>

| Skill | What it does |
|---|---|
| [`bgpt-paper-search`](skills/bgpt-paper-search/SKILL.md) | Search scientific papers and retrieve structured experimental data extracted from full-text studies via the BGPT MCP server. |
| [`bibtex-hygiene`](skills/bibtex-hygiene/SKILL.md) | Clean, deduplicate and validate BibTeX/BibLaTeX bibliographies before submission. |
| [`citation-management`](skills/citation-management/SKILL.md) | Searches OpenAlex, PubMed, and Google Scholar, extracts metadata from DOIs, PMIDs, PMCIDs, arXiv IDs, and URLs via CrossRef, PubMed, and arXiv, then formats, d… |
| [`citation-verification`](skills/citation-verification/SKILL.md) | Verify that every reference in a manuscript really exists and matches its metadata, catching hallucinated, corrupted, mismatched or retracted citations before… |
| [`document-to-text`](skills/document-to-text/SKILL.md) | Convert PDFs, Word, PowerPoint, Excel, HTML and scans into text or Markdown for reading, RAG and extraction. |
| [`firecrawl-research-index`](skills/firecrawl-research-index/SKILL.md) | Query Firecrawl Research Index paper endpoints for topic discovery, source metadata, question-matched passages, and citation-neighbor expansion. |
| [`fulltext-acquisition`](skills/fulltext-acquisition/SKILL.md) | Get the full text of the papers you screened in and attach each file to the right record. |
| [`literature-review`](skills/literature-review/SKILL.md) | Plan, search, synthesise and write a narrative or scoping literature review (a thesis chapter, a review article, a related-work section) with a logged search,… |
| [`open-notebook`](skills/open-notebook/SKILL.md) | Self-hosted, open-source alternative to Google NotebookLM for AI-powered research and document analysis. |
| [`paper-card`](skills/paper-card/SKILL.md) | Write a structured, verified summary (card) of one research paper where every claim carries a page, a verbatim quote and the numbers it rests on, checked by sc… |
| [`paper-lookup`](skills/paper-lookup/SKILL.md) | Search 18 scholarly APIs for papers, preprints, citations, open-access full text, repository records, and journal OA status, and return results with reproducib… |
| [`paperclip`](skills/paperclip/SKILL.md) | Search and read full-text biomedical papers, FDA/PMDA/EMA regulatory documents, clinical trial registries, and UniProt/PDB/ChEMBL entries with the Paperclip CL… |
| [`pyzotero`](skills/pyzotero/SKILL.md) | Reads and writes Zotero libraries from Python with pyzotero 1.13.0 and the Zotero Web API v3: items, collections, tags, attachments, saved searches, full-text… |
| [`reference-manager-interop`](skills/reference-manager-interop/SKILL.md) | Convert a reference library between BibTeX/BibLaTeX (.bib), RIS (.ris) and CSL-JSON (.json) and check that nothing was lost, with a round-trip checker. |
| [`research-lookup`](skills/research-lookup/SKILL.md) | Compile current scholarly evidence for a scientific manuscript or research brief. |
| [`systematic-review-prisma`](skills/systematic-review-prisma/SKILL.md) | Plan, run and report systematic reviews and meta-analyses to PRISMA 2020 standards. |
| [`web-research-apis`](skills/web-research-apis/SKILL.md) | Paid web search and extraction APIs for research: Exa (semantic search, research-paper category, URL content extraction) and Parallel (`parallel-cli` search, U… |

</details>

<details><summary><b>ideation-and-design</b> (10) · Hypothesis generation, experimental design, statistics planning, validation</summary>

| Skill | What it does |
|---|---|
| [`analytical-method-validation`](skills/analytical-method-validation/SKILL.md) | Plans and evaluates analytical method validation, verification, and transfer using Python scripts (plan_validation, check_response, check_accuracy_precision, c… |
| [`experimental-design`](skills/experimental-design/SKILL.md) | Design experiments and studies BEFORE data is collected: choosing a design, randomizing, blocking, and laying out treatment combinations so results are interp… |
| [`hypothesis-generation`](skills/hypothesis-generation/SKILL.md) | Formulate evidence-bounded scientific questions, candidate hypotheses, rival explanations, causal or associational claims, discriminating predictions, measurem… |
| [`iso-standards-readiness`](skills/iso-standards-readiness/SKILL.md) | Prepares and structurally reviews readiness evidence for ISO management-system and laboratory-competence standards - ISO 13485 medical device QMS, ISO 14971 de… |
| [`novelty-prior-art-check`](skills/novelty-prior-art-check/SKILL.md) | Answer "has this been done before?" for a research idea by searching papers (OpenAlex, Semantic Scholar, arXiv), funded grants (NIH RePORTER, NSF awards, CORDI… |
| [`preregistration-osf`](skills/preregistration-osf/SKILL.md) | Prepare an OSF preregistration (hypotheses, sampling and stopping rule, exclusions, variables, analysis plan), fetch an existing OSF registration read-only thr… |
| [`relsa-severity-assessment`](skills/relsa-severity-assessment/SKILL.md) | Multivariate severity assessment and humane endpoint prediction for laboratory animal studies using the RELSA (RELative Severity Assessment) score and ARIMA-ba… |
| [`research-ideation`](skills/research-ideation/SKILL.md) | Generate, critique and rank research ideas in structured modes: framework-driven ideation (abstraction ladder, problem reformulation, analogy), evidence-aware… |
| [`statistical-power`](skills/statistical-power/SKILL.md) | Sample-size and statistical power calculations for planning studies. |
| [`uncertainty-and-units`](skills/uncertainty-and-units/SKILL.md) | Track physical units and propagate measurement uncertainty in scientific calculations using pint and uncertainties. |

</details>

<details><summary><b>data-science-and-ml</b> (34) · Data analysis, statistics and machine learning libraries</summary>

| Skill | What it does |
|---|---|
| [`aeon`](skills/aeon/SKILL.md) | This skill should be used for time series machine learning tasks including classification, regression, clustering, forecasting, anomaly detection, segmentation… |
| [`bayesian-workflow-stan`](skills/bayesian-workflow-stan/SKILL.md) | Runs a disciplined Bayesian workflow with Stan (CmdStanPy or brms/cmdstanr) - prior predictive checks, a fitting run, a hard diagnostics gate (divergences, tre… |
| [`causal-inference-panel`](skills/causal-inference-panel/SKILL.md) | Estimates treatment effects from panel data with difference-in-differences and event studies - checks the panel design, chooses an estimator that is valid unde… |
| [`dask`](skills/dask/SKILL.md) | Distributed computing for larger-than-RAM pandas/NumPy workflows. |
| [`datalad`](skills/datalad/SKILL.md) | Retrieve, version, and publish scientific datasets with DataLad and git-annex, and capture computational provenance with datalad run, rerun, and containers-run. |
| [`exploratory-data-analysis`](skills/exploratory-data-analysis/SKILL.md) | Perform bounded, local exploratory analysis of explicitly supported scientific files. |
| [`get-available-resources`](skills/get-available-resources/SKILL.md) | Detect host inventory and effective CPU, memory, disk, scheduler, container, and accelerator limits when a user asks for resource-aware planning or before a cl… |
| [`hugging-science`](skills/hugging-science/SKILL.md) | Use when the user is doing AI/ML work in a scientific domain such as biology, chemistry, physics, astronomy, climate, genomics, materials, medicine, ecology, e… |
| [`lamindb`](skills/lamindb/SKILL.md) | Use when working with LaminDB, the open-source lineage-native lakehouse for biological datasets and models. |
| [`matlab`](skills/matlab/SKILL.md) | Designs, reviews, and migrates MATLAB R2026a and GNU Octave numerical code, covering functions with arguments blocks, arrays and indexing, tables and timetable… |
| [`meta-analysis`](skills/meta-analysis/SKILL.md) | Pools study results into a random-effects meta-analysis with REML, heterogeneity (Q, I2, tau2, prediction interval), meta-regression on moderators, three-level… |
| [`mixed-effects-models`](skills/mixed-effects-models/SKILL.md) | Fits and reports linear and generalized mixed-effects (multilevel, hierarchical, repeated-measures) models with random intercepts and slopes, checks the groupi… |
| [`modal`](skills/modal/SKILL.md) | Run Python and GPU workloads on Modal (serverless cloud) with the Modal SDK. |
| [`networkx`](skills/networkx/SKILL.md) | Create, analyze, and visualize complex networks and graphs in Python with NetworkX. |
| [`optimize-for-gpu`](skills/optimize-for-gpu/SKILL.md) | GPU-accelerates scientific Python on NVIDIA hardware and verifies that the result is correct and faster. |
| [`polars`](skills/polars/SKILL.md) | High-performance DataFrame library for Python ETL, analytics, and pandas migration. |
| [`pufferlib`](skills/pufferlib/SKILL.md) | Version-aware guidance for PufferLib reinforcement-learning environments, vectorization, policies, PuffeRL training, evaluation, and safe checkpoint review. |
| [`pymc`](skills/pymc/SKILL.md) | Builds, fits, checks, and compares Bayesian models in Python with PyMC and ArviZ. |
| [`pymoo`](skills/pymoo/SKILL.md) | Solves single- and multi-objective optimization problems in Python with pymoo, using NSGA-II, NSGA-III, MOEA/D, SPEA2, RVEA, GA, DE and PSO. |
| [`pytorch-lightning`](skills/pytorch-lightning/SKILL.md) | Organizes PyTorch training code with the lightning package (PyTorch Lightning): LightningModule, LightningDataModule, Trainer, callbacks such as ModelCheckpoin… |
| [`r-tidyverse-analysis`](skills/r-tidyverse-analysis/SKILL.md) | Run R analyses non-interactively and reproducibly. |
| [`scikit-learn`](skills/scikit-learn/SKILL.md) | Covers classical machine learning in Python with scikit-learn (sklearn): classification and regression estimators, clustering and dimensionality reduction, pre… |
| [`scikit-survival`](skills/scikit-survival/SKILL.md) | Builds, evaluates, and audits right-censored survival analysis workflows with scikit-survival (sksurv): Cox PH, Coxnet, IPC ridge, survival trees, forests, boo… |
| [`shap`](skills/shap/SKILL.md) | Explain and audit machine-learning predictions with SHAP. |
| [`simpy`](skills/simpy/SKILL.md) | Builds, tests, and analyzes bounded process-based discrete-event simulations in Python with SimPy 4.1.2: Environment, Timeout, Process, AnyOf/AllOf conditions,… |
| [`stable-baselines3`](skills/stable-baselines3/SKILL.md) | Production-ready reinforcement learning algorithms (PPO, SAC, DQN, TD3, DDPG, A2C) with scikit-learn-like API. |
| [`statistical-analysis`](skills/statistical-analysis/SKILL.md) | Guided statistical analysis for research data - test selection, assumption checking, effect sizes, power analysis, Bayesian alternatives, and APA-formatted rep… |
| [`statsmodels`](skills/statsmodels/SKILL.md) | Statistical models library for Python. |
| [`sympy`](skills/sympy/SKILL.md) | Use when you need exact symbolic math in Python: algebra, calculus, equation solving, symbolic linear algebra, or code generation via lambdify/LaTeX. |
| [`timesfm-forecasting`](skills/timesfm-forecasting/SKILL.md) | Zero-shot time series forecasting with Google's TimesFM foundation model. |
| [`torch-geometric`](skills/torch-geometric/SKILL.md) | PyTorch Geometric (PyG) for graph neural networks: node/link/graph classification, message passing (GCN, GAT, GraphSAGE, GIN), heterogeneous graphs, neighbor… |
| [`transformers`](skills/transformers/SKILL.md) | Hugging Face Transformers for loading Hub models, running pipeline inference, text generation, and Trainer fine-tuning on NLP, vision, audio, and multimodal ta… |
| [`umap-learn`](skills/umap-learn/SKILL.md) | Reduces and embeds high-dimensional data with umap-learn (UMAP) in Python, including 2D/3D visualization, supervised and semi-supervised UMAP, DensMAP, Aligned… |
| [`zarr-python`](skills/zarr-python/SKILL.md) | Guides use of Zarr-Python 3 for storing chunked, compressed N-dimensional arrays and groups, with local, in-memory, ZIP, and fsspec-backed S3/GCS/HTTP stores,… |

</details>

<details><summary><b>visualization-and-presentation</b> (9) · Figures, schematics, posters, slides and talks</summary>

| Skill | What it does |
|---|---|
| [`academic-plotting`](skills/academic-plotting/SKILL.md) | Generates publication-quality figures for ML papers from research context. |
| [`generate-image`](skills/generate-image/SKILL.md) | Generate or edit images with AI models through the OpenRouter Image API (Gemini, Seedream, Recraft, GPT-Image, Riverflow). |
| [`latex-posters`](skills/latex-posters/SKILL.md) | Creates research posters in LaTeX with beamerposter, tikzposter, or baposter, covering page sizes (A0, A1, 36x48 inch), multi-column layouts, color schemes, fi… |
| [`matplotlib`](skills/matplotlib/SKILL.md) | Low-level plotting library for full customization. |
| [`pptx-posters`](skills/pptx-posters/SKILL.md) | Create and audit editable scientific posters in macro-free PowerPoint (.pptx) from author-approved local content and assets. |
| [`scientific-schematics`](skills/scientific-schematics/SKILL.md) | Generates publication-style scientific diagrams as raster PNG images from a natural-language prompt, using Nano Banana 2 via OpenRouter, then scores each image… |
| [`scientific-slides`](skills/scientific-slides/SKILL.md) | Build slide decks and presentations for research talks. |
| [`scientific-visualization`](skills/scientific-visualization/SKILL.md) | Create and audit truthful, accessible, publication-ready scientific figures with Matplotlib, Seaborn, or Plotly. |
| [`seaborn`](skills/seaborn/SKILL.md) | Statistical visualization with pandas integration. |

</details>

<details><summary><b>knowledge-and-rag</b> (4) · Vector databases, embeddings, RAG and knowledge graphs over research corpora</summary>

| Skill | What it does |
|---|---|
| [`paper-corpus-rag`](skills/paper-corpus-rag/SKILL.md) | Answer questions over the user's own folder of research PDFs with citations to the exact file and page, by converting PDFs to page-marked Markdown with a quali… |
| [`research-knowledge-graph`](skills/research-knowledge-graph/SKILL.md) | Turn a bibliography or literature corpus into a knowledge graph of papers, authors, venues, topics and citation links, then analyze it (citation clusters, key… |
| [`sentence-transformers`](skills/sentence-transformers/SKILL.md) | Generates sentence, text, and image embeddings locally with the Python sentence-transformers (SBERT) library, using pre-trained Hugging Face models such as all… |
| [`vector-search`](skills/vector-search/SKILL.md) | Choose and use a vector store for research retrieval and RAG: FAISS or Chroma locally, Qdrant or Pinecone hosted or at scale. |

</details>

<details><summary><b>scientific-databases</b> (12) · Programmatic access to public scientific databases and APIs</summary>

| Skill | What it does |
|---|---|
| [`bioservices`](skills/bioservices/SKILL.md) | Unified Python interface to 40+ bioinformatics services. |
| [`cellxgene-census`](skills/cellxgene-census/SKILL.md) | Query the CZ CELLxGENE Census programmatically for versioned public single-cell and spatial transcriptomics data. |
| [`database-lookup`](skills/database-lookup/SKILL.md) | Query documented public database APIs with explicit endpoints, filters, pagination, and provenance. |
| [`depmap`](skills/depmap/SKILL.md) | Query the Cancer Dependency Map (DepMap) for cancer cell line gene dependency scores (CRISPR Chronos), drug sensitivity data, and gene effect profiles. |
| [`genomic-coordinates`](skills/genomic-coordinates/SKILL.md) | Convert genomic intervals between coordinate conventions, normalise and compare variant representations, and detect assembly or contig-naming mismatches before… |
| [`gget`](skills/gget/SKILL.md) | Queries 20+ bioinformatics databases and analysis services through the gget CLI and Python package, covering Ensembl gene search, info and sequences (ref, sear… |
| [`imaging-data-commons`](skills/imaging-data-commons/SKILL.md) | Query and download public cancer imaging data from NCI Imaging Data Commons. |
| [`ncats-arax`](skills/ncats-arax/SKILL.md) | Queries the NCATS Translator ARAX production API for bounded, typed, provenance-rich one-hop and endpoint-pinned two-hop biomedical knowledge-graph relationshi… |
| [`onekgpd`](skills/onekgpd/SKILL.md) | Query the 1000 Genomes Project dataset (3,202 whole-genome-sequenced individuals, GRCh38) at the level of individual participants. |
| [`ontology-term-resolution`](skills/ontology-term-resolution/SKILL.md) | Resolve free-text scientific labels to ontology term IDs and validate existing CURIEs against the EBI Ontology Lookup Service (OLS4). |
| [`pytdc`](skills/pytdc/SKILL.md) | Uses the PyTDC package (import tdc, Therapeutics Data Commons) to discover therapeutic ML tasks from tdc.metadata, plan and load approved datasets, apply task-… |
| [`usfiscaldata`](skills/usfiscaldata/SKILL.md) | Query the U.S. |

</details>

<details><summary><b>life-sciences</b> (32) · Genomics, single-cell, proteomics, neuroscience and systems biology</summary>

| Skill | What it does |
|---|---|
| [`13c-metabolic-flux`](skills/13c-metabolic-flux/SKILL.md) | Estimates intracellular metabolic fluxes from steady-state carbon-13 isotope-tracing measurements using validated atom maps, mfapy isotope simulation, constrai… |
| [`alphagenome`](skills/alphagenome/SKILL.md) | Look up precomputed AlphaGenome Atlas effects for any GRCh38 single-nucleotide variant (AVI score with Phred and 18 SHAP feature attributions, plus raw and qua… |
| [`anndata`](skills/anndata/SKILL.md) | Data structure for annotated matrices in single-cell analysis. |
| [`arboreto`](skills/arboreto/SKILL.md) | Infer gene regulatory networks (GRNs) from gene expression data using scalable algorithms (GRNBoost2, GENIE3). |
| [`bids`](skills/bids/SKILL.md) | Organizes, queries, validates, and converts neuroscience and biomedical datasets using the Brain Imaging Data Structure (BIDS) standard, covering MRI, PET, EEG… |
| [`biopython`](skills/biopython/SKILL.md) | Provides Biopython (Bio.Seq, Bio.SeqIO, Bio.Align, Bio.Entrez, Bio.Blast, Bio.PDB, Bio.Phylo, Bio.motifs, Bio.SeqUtils, Bio.Restriction) for sequence handling,… |
| [`bulk-rnaseq`](skills/bulk-rnaseq/SKILL.md) | End-to-end bulk RNA-seq orchestrator: takes raw FASTQ reads through QC and trimming (FastQC, fastp/Trim Galore), alignment and quantification (STAR, Salmon, f… |
| [`cobrapy`](skills/cobrapy/SKILL.md) | Runs constraint-based metabolic modeling with COBRApy (Python, import cobra) on genome-scale models in SBML, JSON, YAML, or MATLAB format. |
| [`deeptools`](skills/deeptools/SKILL.md) | Runs deepTools command-line programs on NGS alignment data: bamCoverage and bamCompare for BAM to bigWig/bedGraph with RPGC, CPM, RPKM or BPM normalization, mu… |
| [`esm`](skills/esm/SKILL.md) | Covers the EvolutionaryScale/Biohub `esm` Python SDK: ESM3 generative protein design (sequence, structure and function tracks, chain-of-thought), ESMC embeddin… |
| [`etetoolkit`](skills/etetoolkit/SKILL.md) | Analyze, manipulate, compare, annotate, and visualize phylogenetic or other hierarchical trees with ETE 4. |
| [`flowio`](skills/flowio/SKILL.md) | Read, inspect, and write Flow Cytometry Standard (FCS) 2.0, 3.0, and 3.1 files with FlowIO. |
| [`folklore-variant-evidence`](skills/folklore-variant-evidence/SKILL.md) | Retrieve ClinGen gene-disease validity assertions for a public gene or disease, and review source-linked public evidence and literature for one supported GRCh3… |
| [`genomic-intelligence`](skills/genomic-intelligence/SKILL.md) | Predict regulatory features, gene structure, and expression directly from DNA sequence using Genomic Intelligence's hosted transformer DNA language models: no… |
| [`gtars`](skills/gtars/SKILL.md) | Inspects and plans work with Gtars, the Rust/Python/CLI toolkit for genomic intervals: BED RegionSet set algebra (reduce, setdiff, intersect, closest, cluster,… |
| [`matchms`](skills/matchms/SKILL.md) | Process, clean, compare, and search tandem mass spectra with matchms. |
| [`neurokit2`](skills/neurokit2/SKILL.md) | Use NeuroKit2 to build or audit reproducible research workflows for physiological time-series preprocessing, event/interval analysis, multimodal alignment, var… |
| [`neuropixels-analysis`](skills/neuropixels-analysis/SKILL.md) | Analyze Neuropixels extracellular recordings end-to-end with SpikeInterface. |
| [`nextflow`](skills/nextflow/SKILL.md) | Build, run, and debug Nextflow data pipelines and nf-core workflows end to end. |
| [`pacsomatic`](skills/pacsomatic/SKILL.md) | Operator toolkit for nf-core/pacsomatic matched tumor-normal workflows from BAM inputs. |
| [`pathogen-variant-surveillance`](skills/pathogen-variant-surveillance/SKILL.md) | Query live pathogen genomic surveillance data through the GenSpectrum LAPIS API to find which viral lineages are circulating now, how fast they are growing, an… |
| [`pathway-enrichment`](skills/pathway-enrichment/SKILL.md) | Run pathway and gene-set enrichment analysis on gene lists or ranked gene data, then interpret the results. |
| [`polars-bio`](skills/polars-bio/SKILL.md) | Python library polars-bio for genomic interval operations and bioinformatics file I/O on Polars DataFrames, built on Arrow and DataFusion. |
| [`pydeseq2`](skills/pydeseq2/SKILL.md) | Runs differential expression analysis on bulk RNA-seq count data with PyDESeq2, the Python port of DESeq2. |
| [`pyopenms`](skills/pyopenms/SKILL.md) | Complete mass spectrometry analysis platform. |
| [`pysam`](skills/pysam/SKILL.md) | Python/HTSlib workflows for genomic files. |
| [`scanpy`](skills/scanpy/SKILL.md) | Standard single-cell RNA-seq analysis pipeline. |
| [`scikit-bio`](skills/scikit-bio/SKILL.md) | Python library scikit-bio for biological sequence and community-ecology analysis: DNA/RNA/protein sequences, pair_align alignment, phylogenetic trees (NJ, UPGM… |
| [`scvelo`](skills/scvelo/SKILL.md) | Performs RNA velocity analysis with scVelo on single-cell RNA-seq AnnData objects that have spliced and unspliced layers (from velocyto, STARsolo, kallisto/bus… |
| [`scvi-tools`](skills/scvi-tools/SKILL.md) | Trains and applies scvi-tools probabilistic deep generative models (scVI, scANVI, totalVI, MultiVI, PeakVI, DestVI, Solo, CellAssign, MrVI and others) on AnnDa… |
| [`tiledbvcf`](skills/tiledbvcf/SKILL.md) | Stores and queries genomic variant data in TileDB-VCF datasets using the tiledbvcf Python API and CLI (create, store, export, list, stat). |
| [`waypoint-bio`](skills/waypoint-bio/SKILL.md) | Use when working with Outpost Bio's open microbiome foundation models - the Waypoint checkpoints (Waypoint-6m, Waypoint-45m, Waypoint-170m), the Atlas pretrain… |

</details>

<details><summary><b>chemistry-and-drug-discovery</b> (12) · Cheminformatics, molecular modelling, protein design and pharmacology</summary>

| Skill | What it does |
|---|---|
| [`adaptyv`](skills/adaptyv/SKILL.md) | How to use the Adaptyv Bio Foundry API and Python SDK for protein experiment design, submission, and results retrieval. |
| [`datamol`](skills/datamol/SKILL.md) | Wraps RDKit through the datamol Python library (import datamol as dm) for molecular cheminformatics, returning native rdkit.Chem.Mol objects. |
| [`deepchem`](skills/deepchem/SKILL.md) | Molecular ML with diverse featurizers and pre-built datasets. |
| [`diffdock`](skills/diffdock/SKILL.md) | DiffDock and DiffDock-L molecular docking. |
| [`medchem`](skills/medchem/SKILL.md) | Filters and triages small-molecule libraries with the Python medchem library (datamol-io, v2.0.5) on top of RDKit and datamol. |
| [`molecular-dynamics`](skills/molecular-dynamics/SKILL.md) | Runs and analyzes molecular dynamics simulations using OpenMM and MDAnalysis. |
| [`molfeat`](skills/molfeat/SKILL.md) | Converts SMILES strings or RDKit/datamol molecules into numerical features using molfeat (0.11.0), which provides calculators, scikit-learn compatible transfor… |
| [`pkpd-modeling`](skills/pkpd-modeling/SKILL.md) | Pharmacokinetic and pharmacodynamic modelling and simulation - non-compartmental analysis, compartmental and population PK, PK/PD and exposure-response, TMDD,… |
| [`rdkit`](skills/rdkit/SKILL.md) | Guides use of RDKit (Python) for reading and writing SMILES, MOL/SDF, and InChI, computing descriptors (MW, LogP, TPSA), generating Morgan/MACCS/atom-pair fing… |
| [`rowan`](skills/rowan/SKILL.md) | Rowan is a cloud-native molecular modeling and medicinal-chemistry workflow platform with a Python API. |
| [`tamarind`](skills/tamarind/SKILL.md) | Access a collection of open-source molecular design and structural biology tools on the Tamarind Bio platform, via its REST API or MCP server: no local GPUs r… |
| [`torchdrug`](skills/torchdrug/SKILL.md) | Build and troubleshoot TorchDrug 0.2.1 workflows for molecular graphs, property prediction, self-supervised pretraining, molecule generation, retrosynthesis, p… |

</details>

<details><summary><b>clinical-and-health</b> (9) · Clinical research, medical imaging, pathology and health data</summary>

| Skill | What it does |
|---|---|
| [`clinical-decision-support`](skills/clinical-decision-support/SKILL.md) | Prepare and validate research-only clinical decision-support evaluation, evidence-profile, cohort, survival, biomarker/model, privacy, and governance artifacts. |
| [`clinical-reports`](skills/clinical-reports/SKILL.md) | Generates fail-closed draft JSON templates and runs local deterministic structure and consistency checks for clinical reports: CARE case reports, radiology, pa… |
| [`deidentification-anonymization`](skills/deidentification-anonymization/SKILL.md) | De-identify research data before sharing or analysis - redact direct identifiers from free text (interview transcripts, clinical notes, open survey answers) wi… |
| [`histolab`](skills/histolab/SKILL.md) | Extracts tiles and preprocesses H&E whole slide images with the histolab Python library (OpenSlide), covering slide inspection, tissue masks (TissueMask, Bigge… |
| [`irb-ethics-application`](skills/irb-ethics-application/SKILL.md) | Draft the human-subjects ethics (IRB/REC) application and a plain-language informed consent form for a research study, screen which review path is likely (exem… |
| [`pathml`](skills/pathml/SKILL.md) | Covers local, research-only computational pathology with PathML 3.0.5: loading and tiling whole-slide images (OpenSlide, Bio-Formats), preprocessing and QC pip… |
| [`pydicom`](skills/pydicom/SKILL.md) | Reads, inspects, writes, and transforms local DICOM files with pydicom 3.x (dcmread, dcmwrite, pydicom.pixels), including metadata, transfer syntaxes, compress… |
| [`pyhealth`](skills/pyhealth/SKILL.md) | Builds clinical deep-learning pipelines with PyHealth using its Dataset → Task → Model → Trainer → Metrics pattern. |
| [`reporting-guidelines-checker`](skills/reporting-guidelines-checker/SKILL.md) | Check a manuscript or protocol against the right reporting guideline (CONSORT 2025, SPIRIT 2025, STROBE, PRISMA 2020, ARRIVE 2.0, TRIPOD+AI, STARD 2015, CARE,… |

</details>

<details><summary><b>physical-sciences</b> (9) · Physics, astronomy, quantum computing, materials and earth science</summary>

| Skill | What it does |
|---|---|
| [`astropy`](skills/astropy/SKILL.md) | Core Python library for astronomy and astrophysics workflows that need Astropy APIs, including units/quantities, coordinates, FITS I/O, tables, time systems, W… |
| [`cirq`](skills/cirq/SKILL.md) | Google quantum computing framework. |
| [`fluidsim`](skills/fluidsim/SKILL.md) | Plan, configure, inspect, restart, and analyze bounded FluidSim computational-fluid-dynamics simulations with explicit numerical-validity and HPC safety checks. |
| [`geomaster`](skills/geomaster/SKILL.md) | Provides geospatial and Earth observation workflows using GeoPandas, Rasterio, GDAL, Xarray, Shapely, Laspy, PDAL, Google Earth Engine, and STAC/Planetary Comp… |
| [`openpiv`](skills/openpiv/SKILL.md) | Particle Image Velocimetry (PIV) analysis with OpenPIV. |
| [`pennylane`](skills/pennylane/SKILL.md) | Hardware-agnostic quantum ML framework with automatic differentiation. |
| [`pymatgen`](skills/pymatgen/SKILL.md) | Analyzes, validates, converts, and transforms crystal structures and molecules with pymatgen. |
| [`qiskit`](skills/qiskit/SKILL.md) | Build, simulate, transpile, and execute quantum circuits with Qiskit and IBM Quantum Runtime. |
| [`qutip`](skills/qutip/SKILL.md) | Simulate and audit closed and open quantum-system models with QuTiP 5, including deterministic, trajectory, steady-state, spectral, and phase-space workflows. |

</details>

<details><summary><b>mathematics-and-formal-methods</b> (1) · Proof assistants, formal verification and machine-checked mathematics</summary>

| Skill | What it does |
|---|---|
| [`lean4-formalization`](skills/lean4-formalization/SKILL.md) | Formalize a mathematical statement or proof in Lean 4 with Mathlib and report it as proved only when a build gate passes, with no sorry, admit, custom axiom or… |

</details>

<details><summary><b>reproducibility-and-research-software</b> (5) · Computational environments, HPC jobs, replication packages, dataset deposits and reproducibility statements</summary>

| Skill | What it does |
|---|---|
| [`dataset-deposit`](skills/dataset-deposit/SKILL.md) | Prepare a dataset or code archive for deposit in a research repository. |
| [`environment-capture`](skills/environment-capture/SKILL.md) | Record the computational environment of a research project (OS, CPU, RAM, GPU/driver/CUDA, Python and packages, tool versions, git commit, lockfiles) into a JS… |
| [`hpc-slurm`](skills/hpc-slurm/SKILL.md) | Write, validate and debug Slurm batch jobs for research computing. |
| [`replication-package`](skills/replication-package/SKILL.md) | Assemble and audit a journal replication package, meaning a README that follows the Social Science Data Editors template (data availability and provenance, dat… |
| [`reproducibility-statement`](skills/reproducibility-statement/SKILL.md) | Prepare the reproducibility, transparency and open-science parts of a paper, including data and code availability statements, reproducibility checklists (NeurI… |

</details>

<details><summary><b>lab-automation</b> (10) · Lab platforms, ELNs, liquid handlers and manufacturing integrations</summary>

| Skill | What it does |
|---|---|
| [`benchling-integration`](skills/benchling-integration/SKILL.md) | Benchling Python SDK and REST API integration for registry entities, inventory, ELN entries, workflows, Benchling Apps, and Data Warehouse queries. |
| [`dnanexus-integration`](skills/dnanexus-integration/SKILL.md) | Build and operate reproducible genomics workloads on DNAnexus with the dx CLI, dxpy, apps/applets, native workflows, dxCompiler, and Nextflow. |
| [`ginkgo-cloud-lab`](skills/ginkgo-cloud-lab/SKILL.md) | Submit and manage protocols on Ginkgo Bioworks Cloud Lab (cloud.ginkgo.bio), a web-based interface for autonomous lab execution on Reconfigurable Automation Ca… |
| [`lab-hardware-cad`](skills/lab-hardware-cad/SKILL.md) | Design custom laboratory hardware as parametric build123d models and export fabrication-ready STEP, STL, and DXF files - microfluidic chips and molds, optomech… |
| [`labarchive-integration`](skills/labarchive-integration/SKILL.md) | Securely integrate with the official LabArchives ELN REST-like API and Inventory API v1. |
| [`latchbio-integration`](skills/latchbio-integration/SKILL.md) | Build, register, debug, and operate bioinformatics workflows on Latch using the Python SDK, CLI, Latch Data and Registry, Nextflow, Snakemake, programmatic exe… |
| [`omero-integration`](skills/omero-integration/SKILL.md) | Securely inspect and automate microscopy data workflows against OMERO.server with omero-py, BlitzGateway, OMERO CLI, tables, annotations, ROIs, rendering, and… |
| [`opentrons-integration`](skills/opentrons-integration/SKILL.md) | Author, review, migrate, simulate, and troubleshoot official Opentrons Python Protocol API v2 protocols for Flex and OT-2 robots. |
| [`protocolsio-integration`](skills/protocolsio-integration/SKILL.md) | Reads, validates, and exports protocols.io data using the documented REST v3/v4 endpoints and the official MCP endpoint, and builds non-executing mutation plan… |
| [`pylabrobot`](skills/pylabrobot/SKILL.md) | Develop and review PyLabRobot lab-automation resources, liquid-handling plans, offline simulations, and supported-device integrations. |

</details>

<details><summary><b>research-automation</b> (8) · Autonomous research loops, agent harnesses and research artifacts</summary>

| Skill | What it does |
|---|---|
| [`ara-compiler`](skills/ara-compiler/SKILL.md) | Compiles any research input: PDF papers, GitHub repositories, experiment logs, code directories, or raw notes: into a complete Agent-Native Research Artifact… |
| [`ara-research-manager`](skills/ara-research-manager/SKILL.md) | Records research provenance at the end of a coding or research session by scanning the conversation and writing decisions, experiments, dead ends, pivots, clai… |
| [`ara-rigor-reviewer`](skills/ara-rigor-reviewer/SKILL.md) | Performs ARA Seal Level 2 semantic epistemic review of an Agent-Native Research Artifact directory, reading PAPER.md, logic/claims.md, logic/experiments.md, an… |
| [`arbor`](skills/arbor/SKILL.md) | Autonomously improve a real artifact (code, training recipe, agent harness, data pipeline, prompt) against an objective and an evaluator, using Hypothesis Tree… |
| [`autoresearch`](skills/autoresearch/SKILL.md) | Orchestrates end-to-end autonomous AI research projects using a two-loop architecture. |
| [`autoskill`](skills/autoskill/SKILL.md) | Observe the user's screen via screenpipe, detect repeated research workflows, match them against existing research-agent-skills, and draft new skills (or compo… |
| [`research-agent-skills`](skills/research-agent-skills/SKILL.md) | Navigate the Research Agent Skills collection by Kalaris Labs for academia across AI, machine learning, biology, chemistry, medicine, physics, and academic wri… |
| [`research-skill-creator`](skills/research-skill-creator/SKILL.md) | Create, improve and test agent skills for research workflows (paper writing, lab protocols, analysis pipelines, domain databases) that meet the Agent Skills sp… |

</details>

<details><summary><b>ml-training</b> (16) · Model architectures, tokenization, fine-tuning, post-training, distributed training, optimization</summary>

| Skill | What it does |
|---|---|
| [`deepspeed`](skills/deepspeed/SKILL.md) | Covers DeepSpeed for distributed deep learning training and I/O: ZeRO optimization stages, pipeline parallelism, FP16/BF16/FP8 training, 1-bit Adam, sparse att… |
| [`efficient-sequence-architectures`](skills/efficient-sequence-architectures/SKILL.md) | Sub-quadratic sequence models: Mamba selective state-space models (Mamba-1, Mamba-2) and RWKV (RNN/Transformer hybrid, RWKV-7). |
| [`experiment-tracking`](skills/experiment-tracking/SKILL.md) | Log metrics, hyperparameters, artifacts and sweeps for ML training runs with Weights & Biases (wandb), MLflow, TensorBoard or SwanLab. |
| [`fine-tuning-with-trl`](skills/fine-tuning-with-trl/SKILL.md) | Fine-tune LLMs using reinforcement learning with TRL - SFT for instruction tuning, DPO for preference alignment, PPO/GRPO for reward optimization, and reward m… |
| [`huggingface-accelerate`](skills/huggingface-accelerate/SKILL.md) | Wraps existing PyTorch training scripts with HuggingFace Accelerate (Accelerator class, accelerate config, accelerate launch) so the same code runs on CPU, sin… |
| [`llm-compression`](skills/llm-compression/SKILL.md) | Post-training compression of LLMs so they fit and run on smaller GPUs, using bitsandbytes (8-bit/NF4, QLoRA), GPTQ, AWQ, HQQ quantization or Wanda/SparseGPT pr… |
| [`llm-finetuning-frontends`](skills/llm-finetuning-frontends/SKILL.md) | Config-driven LLM fine-tuning front-ends: Unsloth (fast low-memory LoRA/QLoRA), Axolotl (YAML configs, DPO/KTO/ORPO/GRPO, multi-GPU), LLaMA-Factory (WebUI and… |
| [`llm-pretraining-at-scale`](skills/llm-pretraining-at-scale/SKILL.md) | Large-scale LLM pretraining with Megatron-Core (tensor, pipeline, sequence, context and expert parallelism, FP8, MoE) or torchtitan (PyTorch-native 4D parallel… |
| [`llm-rl-frameworks`](skills/llm-rl-frameworks/SKILL.md) | Pick and run a multi-GPU or multi-node RL post-training framework for LLMs: verl, OpenRLHF, slime, miles or torchforge. |
| [`ml-training-recipes`](skills/ml-training-recipes/SKILL.md) | Battle-tested PyTorch training recipes for all domains: LLMs, vision, diffusion, medical imaging, protein/drug discovery, spatial omics, genomics. |
| [`nanogpt`](skills/nanogpt/SKILL.md) | Provides nanoGPT, Karpathy's minimal PyTorch GPT implementation (model.py and train.py), with workflows for training character-level Shakespeare on CPU, reprod… |
| [`optimizing-attention-flash`](skills/optimizing-attention-flash/SKILL.md) | Enables Flash Attention for transformer models using PyTorch native scaled_dot_product_attention (PyTorch 2.2+) or the flash-attn library, including multi-quer… |
| [`peft-fine-tuning`](skills/peft-fine-tuning/SKILL.md) | Fine-tunes LLMs with Hugging Face PEFT, using LoRA, QLoRA, IA3, AdaLoRA, prefix tuning, and prompt tuning so that under 1% of parameters are trained. |
| [`pytorch-fsdp2`](skills/pytorch-fsdp2/SKILL.md) | Adds PyTorch FSDP2 (fully_shard) to training scripts with correct init, sharding, mixed precision/offload config, and distributed checkpointing. |
| [`ray-train`](skills/ray-train/SKILL.md) | Distributed training orchestration across clusters. |
| [`tokenizers`](skills/tokenizers/SKILL.md) | Train, load and inspect subword tokenizers (BPE, WordPiece, Unigram) with HuggingFace Tokenizers or SentencePiece. |

</details>

<details><summary><b>ml-evaluation-and-safety</b> (8) · Evaluation harnesses, interpretability and safety/alignment</summary>

| Skill | What it does |
|---|---|
| [`constitutional-ai`](skills/constitutional-ai/SKILL.md) | Anthropic's method for training harmless AI through self-improvement. |
| [`evaluating-code-models`](skills/evaluating-code-models/SKILL.md) | Evaluates code generation models across HumanEval, MBPP, MultiPL-E, and 15+ benchmarks with pass@k metrics. |
| [`evaluating-llms-harness`](skills/evaluating-llms-harness/SKILL.md) | Evaluates LLMs across 60+ academic benchmarks (MMLU, HumanEval, GSM8K, TruthfulQA, HellaSwag). |
| [`llm-guardrails`](skills/llm-guardrails/SKILL.md) | Safety classifiers and runtime rails for LLM applications: Meta LlamaGuard (prompt/response safety classification), Prompt Guard (prompt-injection and jailbrea… |
| [`nnsight-remote-interpretability`](skills/nnsight-remote-interpretability/SKILL.md) | Provides guidance for interpreting and manipulating neural network internals using nnsight with optional NDIF remote execution. |
| [`pyvene-interventions`](skills/pyvene-interventions/SKILL.md) | Provides guidance for performing causal interventions on PyTorch models using pyvene's declarative intervention framework. |
| [`sparse-autoencoder-training`](skills/sparse-autoencoder-training/SKILL.md) | Provides guidance for training and analyzing Sparse Autoencoders (SAEs) using SAELens to decompose neural network activations into interpretable features. |
| [`transformer-lens-interpretability`](skills/transformer-lens-interpretability/SKILL.md) | Provides guidance for mechanistic interpretability research using TransformerLens to inspect and manipulate transformer internals via HookPoints and activation… |

</details>

<details><summary><b>ml-inference-and-ops</b> (4) · Inference serving, GPU infrastructure, MLOps and observability</summary>

| Skill | What it does |
|---|---|
| [`cloud-gpu-orchestration`](skills/cloud-gpu-orchestration/SKILL.md) | Rent and orchestrate GPUs for research jobs: Lambda Labs on-demand and reserved instances, or SkyPilot multi-cloud launches with spot recovery and cost control. |
| [`llama-cpp`](skills/llama-cpp/SKILL.md) | Runs LLM inference on CPU, Apple Silicon, and consumer GPUs without NVIDIA hardware. |
| [`llm-observability`](skills/llm-observability/SKILL.md) | Trace, evaluate and monitor LLM pipelines with Arize Phoenix (open source, self-hosted) or LangSmith (hosted). |
| [`llm-serving`](skills/llm-serving/SKILL.md) | Serve LLMs for high-throughput batch or API inference with vLLM (default), SGLang or TensorRT-LLM. |

</details>

<details><summary><b>llm-applications</b> (4) · Agent frameworks, prompt engineering and structured generation</summary>

| Skill | What it does |
|---|---|
| [`dspy`](skills/dspy/SKILL.md) | Builds and optimizes language model programs with DSPy (Stanford NLP), using Signatures, modules (Predict, ChainOfThought, ReAct, ProgramOfThought) and optimiz… |
| [`evolving-ai-agents`](skills/evolving-ai-agents/SKILL.md) | Provides guidance for automatically evolving and optimizing AI agents across any domain using LLM-driven evolution algorithms. |
| [`llm-app-frameworks`](skills/llm-app-frameworks/SKILL.md) | Build LLM pipelines, RAG apps and agents when a research tool needs a framework: LangChain, LlamaIndex or CrewAI. |
| [`structured-llm-output`](skills/structured-llm-output/SKILL.md) | Get schema-valid output from LLMs for data extraction and coding with Instructor (Pydantic models and retries over API models), Outlines (grammar-constrained d… |

</details>

<details><summary><b>multimodal-and-emerging</b> (12) · Vision, audio, robotics, data processing and emerging techniques</summary>

| Skill | What it does |
|---|---|
| [`interview-transcription-diarization`](skills/interview-transcription-diarization/SKILL.md) | Transcribe interview or focus-group audio locally with WhisperX (faster-whisper plus pyannote speaker diarization), then quality-check the JSON transcript (unl… |
| [`knowledge-distillation`](skills/knowledge-distillation/SKILL.md) | Compress large language models using knowledge distillation from teacher to student models. |
| [`long-context`](skills/long-context/SKILL.md) | Extend context windows of transformer models using RoPE, YaRN, ALiBi, and position interpolation techniques. |
| [`model-merging`](skills/model-merging/SKILL.md) | Merge multiple fine-tuned models using mergekit to combine capabilities without retraining. |
| [`moe-training`](skills/moe-training/SKILL.md) | Train Mixture of Experts (MoE) models using DeepSpeed or HuggingFace. |
| [`nemo-curator`](skills/nemo-curator/SKILL.md) | GPU-accelerated data curation for LLM training. |
| [`ray-data`](skills/ray-data/SKILL.md) | Scalable data processing for ML workloads. |
| [`robot-vla-policies`](skills/robot-vla-policies/SKILL.md) | Fine-tune, serve and evaluate vision-language-action robot policies: OpenVLA-OFT (LIBERO and ALOHA), openpi (pi0, pi0-fast, pi0.5 on ALOHA, DROID, LIBERO) and… |
| [`segment-anything-model`](skills/segment-anything-model/SKILL.md) | Foundation model for image segmentation with zero-shot transfer. |
| [`speculative-decoding`](skills/speculative-decoding/SKILL.md) | Accelerate LLM inference using speculative decoding, Medusa multiple heads, and lookahead decoding techniques. |
| [`vision-language-models`](skills/vision-language-models/SKILL.md) | Use pretrained vision-language models in research: CLIP (zero-shot image classification, image-text matching, cross-modal retrieval), BLIP-2 (captioning, visua… |
| [`whisper`](skills/whisper/SKILL.md) | Transcribes and translates audio with OpenAI's Whisper (openai-whisper Python package and whisper CLI), covering model sizes from tiny to large plus turbo, lan… |

</details>

<!-- catalog:end -->

## Measured results

Every skill is scored by a static quality rubric and a trigger-routing test. A smaller set has task-outcome tests. All
charts below are drawn from the committed results in [`benchmarks/results/`](benchmarks/results/), and CI fails if a chart
drifts from its data. Methods and caveats: [benchmarks/README.md](benchmarks/README.md).

| What was measured | Result | How much to trust it |
|---|---|---|
| **Static quality score** (structure, triggers, verification rules, tests; 0 to 100) | Mean 47.2 over 250 skills. 57 reach 80. The 92 original skills average 70.1. The 158 skills adapted from other open-source projects average 33.8. | Mechanical score of how a skill is written, not proof that its answers are right. New skills must reach 80 and no skill may score lower than before. |
| **Trigger routing**, keyword matching, 106 reviewed prompts including near misses | Right skill in the top 3 for 99% of prompts, first for 90%. Wrong skill triggered on 8% of near misses. | Reviewed prompts, run on every pull request. |
| **Trigger routing**, Claude Haiku 4.5 as the router, random sample of 99 prompts | Right skill in the top 3 for 96%. No false triggers. | Measured on the earlier library of 283 entries and not rerun for 2.0. |
| **Citation verification**, 18 labeled references | Passed 10 of 10 real ones. Flagged 4 of 4 corrupted and 4 of 4 fabricated ones. | Small sample. Needs network access to Crossref, and a rate-limited run can score lower. |
| **AI-sounding text**, model abstracts with and without `unslop-academic-writing` | Slop index 83% lower with the skill. | Pilot with one small model. |
| **Answer quality**, with and without a skill, blind LLM judge, 23 tasks | Skill won 21 of 23. Mean score 7.4 versus 4.3. | Pilot. One small model answered and judged. Covers 26 of the original skills. |

<picture><source media="(prefers-color-scheme: dark)" srcset="PUBLIC/benchmarks/task-outcomes-dark.svg" /><img src="PUBLIC/benchmarks/task-outcomes-light.svg" alt="Dumbbell chart: judge score per task with and without the skill. The skill wins 21 of 23 tasks, mean 7.4 versus 4.3." width="100%" /></picture>

<table>
<tr>
<td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="PUBLIC/benchmarks/slop-dark.svg" /><img src="PUBLIC/benchmarks/slop-light.svg" alt="Bar chart: mean slop index 0.8 with the unslop skill, 5.0 without it, 2.9 for human abstracts. 83 percent lower with the skill." width="100%" /></picture></td>
<td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="PUBLIC/benchmarks/citations-dark.svg" /><img src="PUBLIC/benchmarks/citations-light.svg" alt="Bar chart: citation-verification passed 10 of 10 real references and flagged 4 of 4 corrupted and 4 of 4 fabricated ones." width="100%" /></picture></td>
</tr>
<tr>
<td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="PUBLIC/benchmarks/routing-dark.svg" /><img src="PUBLIC/benchmarks/routing-light.svg" alt="Grouped bars: on a random sample of 99 prompts an LLM router picks the right skill in its top 3 for 96 percent with no false triggers, versus 77 percent and 4 percent false triggers for keyword routing." width="100%" /></picture></td>
<td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="PUBLIC/benchmarks/quality-dark.svg" /><img src="PUBLIC/benchmarks/quality-light.svg" alt="Histogram of static quality scores on rubric v2: 57 of 250 skills reach 80, mean 47.2." width="100%" /></picture></td>
</tr>
</table>

**What has not been measured yet**

- The 47 new skills have **not** been tested on the cross-model task-eval matrix, which compares a weak model with and
  without a skill against a stronger model. The tool exists ([`benchmarks/task_evals/matrix.py`](benchmarks/README.md)),
  but no full cross-model run has been done. Their quality scores and routing are checked. Their task outcomes are not.
- Task-outcome results come from one small model and cover 26 original skills only.
- No study with real researchers has been done.
- The R, CmdStan, Lean and WhisperX code paths have not been run locally.
- Some facts inside skills are marked `[UNVERIFIED]` because no primary source could be checked. Treat them as leads.

## Case study: a whole-brain simulation paper

<a href="https://github.com/KalarisLabs/fly-brain-resuscitation"><img src="https://raw.githubusercontent.com/KalarisLabs/fly-brain-resuscitation/main/assets/banner.png" alt="Simulated adult fruit fly brain during the reperfusion runaway, from the fly-brain-resuscitation study" width="100%" /></a>

[Reviving a model fly brain](https://github.com/KalarisLabs/fly-brain-resuscitation) is a Kalaris Labs preprint about
oxygen loss and recovery in a computer simulation of the whole adult *Drosophila* brain (139,255 neurons). Claude worked
through Research Agent Skills and Kalaris Labs Myriad from the first hypothesis to the finished paper, under the author's
direction. This is disclosed in the paper, and Claude is not an author.

| Stage | What the agent produced | How the skills shaped it |
|---|---|---|
| **Question** | 6 preregistered hypotheses with rival explanations and falsification thresholds, frozen before any simulation ran | [`hypothesis-generation`](https://skills.kalarislabs.com/skills/hypothesis-generation) workflow, cited in the [preregistration](https://github.com/KalarisLabs/fly-brain-resuscitation/blob/main/docs/HYPOTHESES.md) |
| **Literature** | 82 Crossref-verified sources and an 81-row parameter table, with 6 values flagged `UNVERIFIED` instead of guessed | [`citation-verification`](https://skills.kalarislabs.com/skills/citation-verification) caught 2 DOIs that resolved to the wrong papers |
| **Experiments** | 3,487 analysed simulation runs | One preregistered hypothesis was **falsified** and reported as such |
| **Output** | 30-page paper, supplement, 19 figures, unit-tested code | Every headline claim is tied to its source file in [`KEY_CLAIMS.json`](https://github.com/KalarisLabs/fly-brain-resuscitation/blob/main/paper/KEY_CLAIMS.json) |

<sub><b>Scope:</b> the results are predictions of a simplified simulation. They are not evidence about living tissue,
clinical brain death or human resuscitation. See the study's
<a href="https://github.com/KalarisLabs/fly-brain-resuscitation/blob/main/docs/LIMITATIONS.md">limitations</a>.
This is one case, written by the same team that wrote the skills, and it is not a controlled test.</sub>

## Upgrading to 2.0

Version 2.0 goes from 283 to 250 skills. 80 skills were renamed, folded into a successor or removed. 47 skills are new.

- **Old names still install.** `research-agent-skills install <old-name>` installs the successor skill and prints a
  notice. Removed skills fail with the reason.
- **Find a renamed skill** in the [old-name to new-skill table](RELEASE_NOTES/v2.0.0.md#full-old-name-to-new-skill-table).
  The content of a folded skill is kept in the successor's `references/` folder.
- **Reinstall** to get the new layout: run `npx skills update`, or run your install command again. Delete folders of old
  skills that you copied by hand, and update any prompt or script that names an old skill.
- **Read more:** [Release notes 2.0.0](RELEASE_NOTES/v2.0.0.md) (new skills by research stage, known limitations) and the
  [changelog](CHANGELOG.md#200---2026-12-22).

## In other languages

The same description, in the languages many researchers work in. The skills themselves are written in English, and your
agent can answer you in your own language.

| Language | Description |
|---|---|
| **简体中文** | 帮助 AI 编程智能体完成真实科研工作的智能体技能（Agent Skills）：查找并核实论文、撰写基金申请书和论文、做统计分析、准备伦理审查材料。 |
| **Español** | Habilidades (skills) para agentes de IA que les permiten hacer trabajo de investigación real: buscar y verificar artículos, redactar propuestas de financiación y artículos científicos, hacer análisis estadísticos y superar la revisión ética. |
| **Português** | Habilidades (skills) para agentes de IA que ajudam em trabalho de pesquisa de verdade: encontrar e verificar artigos, escrever propostas de financiamento e artigos científicos, fazer análises estatísticas e passar pela revisão ética. |
| **Deutsch** | Agent Skills, mit denen KI-Agenten echte Forschungsarbeit leisten: Fachartikel finden und prüfen, Förderanträge und Aufsätze schreiben, Statistik rechnen und den Ethikantrag vorbereiten. |
| **Français** | Des « skills » (compétences) pour agents d'IA qui les aident à faire un vrai travail de recherche : trouver et vérifier des articles, rédiger des demandes de financement et des articles scientifiques, réaliser des analyses statistiques et préparer le dossier d'éthique. |
| **日本語** | AIエージェントが実際の研究作業を進めるためのエージェントスキル。論文の検索と検証、研究助成の申請書や論文の執筆、統計解析、倫理審査の準備に対応します。 |
| **한국어** | AI 에이전트가 실제 연구 업무를 할 수 있도록 돕는 에이전트 스킬입니다. 논문 검색과 검증, 연구비 신청서와 논문 작성, 통계 분석, 윤리 심의 준비를 지원합니다. |
| **हिन्दी** | AI एजेंट को असली शोध-कार्य में मदद करने वाले एजेंट स्किल: शोध-पत्र खोजना और जाँचना, अनुदान प्रस्ताव और शोध-पत्र लिखना, सांख्यिकीय विश्लेषण करना और नैतिकता समीक्षा (एथिक्स रिव्यू) की तैयारी करना। |

## FAQ

### Do AI agents make up citations?

Yes, they can. An AI model writes references that look right but do not exist, or that mix up authors, titles and DOIs.
Never accept references written from memory. Export them from a publisher or Crossref, then run
[`citation-verification`](https://skills.kalarislabs.com/skills/citation-verification). It checks each reference
against Crossref, DataCite, OpenAlex and arXiv, and reports verified, mismatched, not found and retracted entries. It
confirms that a paper exists and matches its record. It cannot tell you whether the paper supports your sentence.

### Can I use this for an NIH grant?

You can use it to help draft and check one. [`research-grants`](https://skills.kalarislabs.com/skills/research-grants)
covers NIH and many other funders, [`data-management-sharing-plan`](https://skills.kalarislabs.com/skills/data-management-sharing-plan)
prepares the data management and sharing plan, [`fellowship-applications`](https://skills.kalarislabs.com/skills/fellowship-applications)
covers NIH F and K awards, and [`funder-opportunity-search`](https://skills.kalarislabs.com/skills/funder-opportunity-search)
finds open calls. Funder rules change, so the skills keep page limits and deadlines in dated files and tell the agent to
check the funder's current page. You still need to read the current funding announcement, and funders set their own
rules on AI use in applications. The skills do not submit anything or predict whether you will be funded.

### Does it work with Codex, Cursor and other agents, not only Claude?

Yes. The skills follow the open Agent Skills format. The install command supports Claude Code, OpenAI Codex, Cursor,
Gemini CLI, GitHub Copilot, OpenCode and Windsurf, plus other agents that read skills. See [how to install](#how-to-install-in-under-a-minute).
Some details, such as tool permissions, differ between agents.

### Is my data sent anywhere?

The skills are local files. Three things can send data out:

- **Your agent.** It sends your prompts and the files it reads to its own model provider, under that provider's terms.
  The skills do not change this. Check what your ethics approval and data agreements allow before you use any cloud AI
  tool on sensitive data. [`deidentification-anonymization`](https://skills.kalarislabs.com/skills/deidentification-anonymization)
  helps remove identifiers first.
- **Skill scripts.** Some scripts call public services such as Crossref, OpenAlex, arXiv and PubMed, or services you
  set up with your own key. Allowed web domains are reviewed and listed in [`security/allowed-domains.txt`](security/allowed-domains.txt).
- **Installers.** The installers in this repository contain no telemetry. The skills.sh tool reports anonymous install
  counts, which its directory uses for rankings.

### Can AI write my research paper?

It can make you much faster at outlining, drafting from your own results, editing, formatting and checking references.
You remain the author: every claim, number and citation must be yours and verified. Most publishers allow AI assistance
with disclosure and do not allow AI as an author. Universities set their own rules for theses. Check the current policy
of your journal and institution.

### How do I make AI-assisted writing not sound like AI?

Use [`unslop-academic-writing`](https://skills.kalarislabs.com/skills/unslop-academic-writing). It fixes vague content
before it fixes word choice and can match a sample of your own writing. It improves clarity. It is not a way to hide AI use.

### Do I need to know how to code?

No. You install with one command and then ask your agent in plain language. Some skills run Python or R scripts for you.
You do not need to read them, but you should read the report they produce.

### Can it help with an ethics (IRB) application?

It can draft the application and a plain-language consent form and check them against a list of required parts
([`irb-ethics-application`](https://skills.kalarislabs.com/skills/irb-ethics-application)). It cannot approve anything.
Your ethics board decides, and you must use your institution's current forms and rules.

### Can it help with a systematic review or meta-analysis?

Yes. [`systematic-review-prisma`](https://skills.kalarislabs.com/skills/systematic-review-prisma) covers the protocol, search
strings, deduplication, screening and the PRISMA 2020 flow diagram. [`meta-analysis`](https://skills.kalarislabs.com/skills/meta-analysis)
pools results and checks heterogeneity and small-study effects. See the [review guide](docs/guides/systematic-review.md).

### Which skills should I install first?

Start with the skills for the task in front of you: use the [stage table](#what-can-i-ask-my-ai-agent-to-do) or the
[catalog](#skill-catalog-find-a-skill-for-your-research-stage-or-field). Installing everything works, but it adds every
skill description to your agent's context. The `research-essentials` bundle is a small general starting set.

### A skill I used is gone after the update. What do I do?

It was probably renamed or folded into another skill in 2.0. Look it up in the
[old-name table](RELEASE_NOTES/v2.0.0.md#full-old-name-to-new-skill-table). `research-agent-skills install <old-name>`
installs the successor automatically.

### Is it free? Can I use it at my university or company?

Yes. The license is MIT. Some skills describe third-party software or bundle publisher templates that have their own
licenses (see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).

### Is there an npm package?

No. `npx skills` is the open skills.sh tool, which installs straight from this GitHub repository. There is no
`research-agent-skills` package on the npm registry, and any package using that name is not ours. The Python package
`research-agent-skills` is an optional installer.

### How do I know the skills are any good?

See [Measured results](#measured-results), including the list of what has not been measured. In short: quality and
routing are checked on every pull request, answer quality has only been tested in small pilots, and the 47 new skills
have not yet been tested across models.

More questions: [docs/faq.md](docs/faq.md).

## Documentation and community

- **Getting started:** [Installation](docs/getting-started/installation.md) · [Quickstart](docs/getting-started/quickstart.md)
- **Guides:** [Write a research paper with AI](docs/guides/write-a-research-paper.md) · [Thesis and dissertation](docs/guides/thesis-and-dissertation.md) · [No-slop academic writing](docs/guides/no-slop-academic-writing.md) · [Systematic reviews](docs/guides/systematic-review.md) · [Skills by field](docs/guides/by-field.md)
- **Reference:** [CLI](cli/README.md) · [Architecture](docs/reference/architecture.md) · [Benchmarks](benchmarks/README.md) · [Skill standard](docs/maintainers/skill-standard.md) · [Security](SECURITY.md) · [Roadmap](ROADMAP.md)
- **For AI search and agents:** [`llms.txt`](llms.txt) · [`llms-full.txt`](llms-full.txt) (every skill with tags) · [`catalog/skills.json`](catalog/skills.json)

| Where | What you get |
|---|---|
| [skills.kalarislabs.com](https://skills.kalarislabs.com) | Searchable catalog with install commands |
| [Documentation](https://docs.kalarislabs.com/research-agent-skills) | Guides by research task and field, plus one page per skill |
| [skills.sh](https://skills.sh/kalarislabs/research-agent-skills) | Browse and install individual skills with `npx skills add` |
| [Skills Directory](https://www.skillsdirectory.com/authors/kalarislabs) | Independent security grades for each skill |
| [SkillsMP](https://skillsmp.com) | Indexes public `SKILL.md` files, searchable by task |
| Claude Code plugin marketplace | `/plugin marketplace add KalarisLabs/research-agent-skills` |

Documentation hosting is sponsored by **[Mintlify](https://mintlify.com)**.

## Security

Skills are instructions and code that your agent runs with your permissions, so we treat them like software
dependencies. Every pull request runs specification and policy checks, a prompt-injection and payload linter over all
files, the Cisco AI Defense skill-scanner, CodeQL, Semgrep, Bandit, secret scanning and dependency review. Scripts may
only contact reviewed domains. Releases are checksummed, signed and attested, and the installer detects tampered files.
Version 2.0 also hardened eight skills that failed external audits (see the [release notes](RELEASE_NOTES/v2.0.0.md#security-and-dependency-updates)).
Details and private vulnerability reporting: [SECURITY.md](SECURITY.md).

## Contributing

Researchers are welcome to contribute skills for their field. Start with [CONTRIBUTING.md](CONTRIBUTING.md), the
[skill standard](docs/maintainers/skill-standard.md) and the
[`research-skill-creator`](skills/research-skill-creator/SKILL.md) skill. `make check` runs everything CI runs.
See also [GOVERNANCE.md](GOVERNANCE.md) and [SUPPORT.md](SUPPORT.md).

[![Contributors to Research Agent Skills](https://contrib.rocks/image?repo=KalarisLabs/research-agent-skills)](https://github.com/KalarisLabs/research-agent-skills/graphs/contributors)

## Cite this project

If Research Agent Skills helped your work, please cite it. The "Cite this repository" button on GitHub uses
[CITATION.cff](CITATION.cff).

```bibtex
@software{chowdhury_research_agent_skills_2026,
  author  = {Chowdhury, Sayan and {Kalaris Labs}},
  title   = {Research Agent Skills: AI agent skills for academic writing and scientific research},
  year    = {2026},
  version = {2.0.0},
  url     = {https://github.com/KalarisLabs/research-agent-skills},
  license = {MIT}
}
```

## License

[MIT](LICENSE), copyright 2026 Kalaris Labs. Portions of some skills are adapted from third-party MIT-licensed projects,
and their notices are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Star history

If this saves you time, please star the repository so other researchers can find it.

<a href="https://star-history.com/#KalarisLabs/research-agent-skills&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=KalarisLabs/research-agent-skills&type=Date&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=KalarisLabs/research-agent-skills&type=Date" />
    <img alt="Star history chart: GitHub stars of KalarisLabs/research-agent-skills over time" src="https://api.star-history.com/svg?repos=KalarisLabs/research-agent-skills&type=Date" width="100%" />
  </picture>
</a>

---

<div align="center">

Created and maintained by [Sayan Chowdhury](https://kalarislabs.com/team/sayan-chowdhury) at [Kalaris Labs](https://kalarislabs.com).

</div>
