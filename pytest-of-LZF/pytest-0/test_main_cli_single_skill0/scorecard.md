<!-- skill-scorecard-bot -->
## 🏆 Skill Scorecard Report

Automated quality scorecard for **Research Agent Skills** pull requests.
Repository Quality Target: **new skills ≥ 80.0**, existing skills ≥ their baseline · **Eval floor 10 / 3 near misses / 1 trap (new)** · **Routing** · **Line count ≤ 500** · **Clean Security**

### 📊 Scorecard Overview

| Skill | Quality Score (v2) | Bar | Lines | Trigger Routing | Evals | Security | Policy | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| [`unslop-academic-writing`](skills/unslop-academic-writing) | **25.3** / 100 | baseline 25.3 | 117 / 500 ✅ | Hit@3: 100% ✅ | n/a | 0 findings ✅ | Valid ✅ | 🟢 **PASS** |

*Evals column: prompts / near misses / traps; new skills need ≥ 10 / ≥ 3 / ≥ 1.*

---
### 🔍 Skill Detail: `unslop-academic-writing`

#### 🎯 Overall Score: **25.3 / 100** (⚠️ **Needs Work**)
> `█████░░░░░░░░░░░░░░░` **25.3%**
> *Tier summary: Below Standard for new skills (≥ 80.0); existing skills must not drop below baseline*
> *Existing skill: gated by its ratchet baseline 25.3 (tools/quality_baseline.json); the score may not drop.*

##### 📑 Rubric Breakdown (v2, docs/maintainers/skill-standard.md)

| Rubric Category | Earned | Max | Progress | Status / Feedback |
| :--- | :---: | :---: | :---: | :--- |
| **Description & routing** | 9.0 | 13.0 | `███████░░░` | ⚠️ partial |
| **Lifecycle metadata** | 0.0 | 6.0 | `░░░░░░░░░░` | ❌ missing |
| **When to use / when not** | 0.0 | 3.0 | `░░░░░░░░░░` | ❌ missing |
| **Intake table** | 0.0 | 6.0 | `░░░░░░░░░░` | ❌ missing |
| **MUST/NEVER + lookup rule** | 2.0 | 8.0 | `██░░░░░░░░` | ⚠️ partial |
| **Verify first** | 0.0 | 6.0 | `░░░░░░░░░░` | ❌ missing |
| **Procedure (commands)** | 5.8 | 10.0 | `██████░░░░` | ⚠️ partial |
| **Verification gate** | 0.0 | 8.0 | `░░░░░░░░░░` | ❌ missing |
| **Output contract** | 0.0 | 8.0 | `░░░░░░░░░░` | ❌ missing |
| **Stop and escalate** | 0.0 | 8.0 | `░░░░░░░░░░` | ❌ missing |
| **Worked example (+ unverified case)** | 0.0 | 7.0 | `░░░░░░░░░░` | ❌ missing |
| **Known traps** | 0.0 | 4.0 | `░░░░░░░░░░` | ❌ missing |
| **Related skills** | 1.0 | 4.0 | `██░░░░░░░░` | ⚠️ partial |
| **Scripts** | 3.5 | 5.0 | `███████░░░` | ⚠️ partial |
| **Length budget** | 4.0 | 4.0 | `██████████` | ✅ |
| **Prose Slop Penalty** | 0.0 | 0.0 | `[Clean]` | 🛡️ Clean prose (no AI fluff) |

##### 📏 Line Count & Size
- **`SKILL.md` length**: **117 lines** (Repository limit: ≤ 500 lines) ✅
- **Structure**: Keep `SKILL.md` focused as an index/workflow; place detail under `references/`.

##### 🧭 Trigger Routing Benchmark
- **Eval Suite**: `evals/unslop-academic-writing/evals.json` (12 test prompts)
- **Sensitivity (Positive Prompts)**: Hit@1 = **88%** (7/8) · Hit@3 = **100%** (8/8) ✅
- **Specificity (Near Misses)**: False-trigger rate = **0%** ✅

<details>
<summary><b>View 12 Routing Test Cases</b></summary>

| Expected | Prompt | Rank | Top 3 Matches |
| :---: | :--- | :---: | :--- |
| ✅ Trigger | My introduction sounds like ChatGPT wrote it: delve, pivotal role, tapestry. Rew | #1 | `unslop-academic-writing`, `experimental-design`, `moe-training` |
| ✅ Trigger | Remove the AI slop and em dashes from this thesis chapter without changing the c | #1 | `unslop-academic-writing`, `thesis-proposal`, `literature-review` |
| 🛑 Near Miss | Translate my abstract into Spanish. | None | `abstract-and-title`, `whisper`, `cell-press` |
| ✅ Trigger | Our NIH R01 specific aims page was drafted with an AI assistant and reads way to | #1 | `unslop-academic-writing`, `research-grants`, `novelty-prior-art-check` |
| ✅ Trigger | Check draft.tex for AI slop before submission, especially paragraphs that sound  | #1 | `unslop-academic-writing`, `abstract-and-title`, `statistical-analysis` |
| ✅ Trigger | I used an LLM to polish my reviewer rebuttal, and now every paragraph starts wit | #1 | `unslop-academic-writing`, `rebuttal-and-response-to-reviewers`, `citation-verification` |
| ✅ Trigger | A co-author pasted ChatGPT edits into manuscript.docx and left 'Certainly!' and  | #1 | `unslop-academic-writing`, `research-ideation`, `constitutional-ai` |
| ✅ Trigger | Rewrite this methods-results paragraph in plain academic prose so it keeps all e | #1 | `unslop-academic-writing`, `paper-card`, `umap-learn` |
| ✅ Trigger | This paragraph says our model 'significantly outperforms baselines across a wide | #3 | `statistical-consistency-check`, `paper-card`, `unslop-academic-writing` |
| 🛑 Near Miss | Cut my 340-word manuscript abstract down to 250 words for PLOS ONE and suggest t | None | `abstract-and-title`, `plos`, `nature-portfolio` |
| 🛑 Near Miss | Check whether all 42 DOIs and references in my ChatGPT-assisted manuscript actua | None | `citation-verification`, `paper-corpus-rag`, `apa7` |
| 🛑 Near Miss | Clean up my references.bib file: fix duplicate entries, restore uppercase acrony | None | `bibtex-hygiene`, `citation-management`, `apa7` |
</details>

##### 🛡️ Security & Policy Verification
- **Prompt Injection & Code Safety (`lint_injection.py`)**: 0 findings detected ✅
- **Spec & Integrity Checks (`validate.py`)**: 0 errors ✅

##### 🚀 How to Level Up This Skill
- **+8.0 pts** ✅ Verification gate: name the command that must exit 0 and cap the fix-and-rerun loop (max 2).
- **+8.0 pts** 📦 Output contract: give a template with status values (verified | unverified | missing | not-applicable), provenance per claim and a 'Not checked' list.
- **+8.0 pts** 🛑 Stop and escalate: >= 3 rows specific to this domain (the generic operating-procedure block earns at most half).
- **+7.0 pts** 🧪 Worked example: one realistic input -> output, plus a case whose correct answer is unverified / not found.
- **+6.0 pts** 🗓️ Metadata: add `last-reviewed: 'YYYY-MM-DD'`, `review-interval-days: '180'` and `status: active` under `metadata`.
- **+6.0 pts** 🛡️ Rules: list >= 3 MUST/NEVER rules and a lookup rule (`do not state X from memory; get it with <script>`; on failure write `[UNVERIFIED: reason]`).

---
*🤖 Scorecard bot automatically evaluated this PR using `tools/skill_scorecard.py`.*
