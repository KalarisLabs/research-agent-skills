---
title: FAQ | Research Agent Skills
description: Answers about using AI agent skills for academic research, including hallucinated citations, AI slop, journal formatting, data privacy, supported agents and academic integrity.
---

# Frequently asked questions

### What are agent skills?

Folders of instructions (`SKILL.md`), references and scripts that an AI agent loads when a task needs them.
They follow the open [Agent Skills specification](https://agentskills.io) and work in Claude Code, Codex, Cursor,
Antigravity, GitHub Copilot, Kiro, OpenCode, Windsurf, Factory Droid, Gemini CLI and Claude.ai.
Gemini CLI requires a supported API key or eligible organization account. Personal Google accounts (including Google AI Pro and Ultra) should use [Antigravity](https://skills.kalarislabs.com/open/antigravity), as explained in [Google’s migration guidance](https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals?hl=en).

### Can AI write my research paper?

It can help you write it faster: outlining, drafting from your results, editing, formatting and checking references.
You remain the author. Every claim, number and citation must be yours and verified. See
[Write a research paper with AI](/guides/write-a-research-paper).

### How do I stop AI from inventing citations?

Never accept references written from memory. Export them from publishers or Crossref, then run `citation-verification`,
which checks each entry against Crossref, OpenAlex and arXiv and flags fabricated or mismatched references.

### How do I make AI-assisted writing not sound like AI?

Use `unslop-academic-writing`. It finds stock phrasing, empty emphasis, stacked hedges and monotone rhythm, and it
rewrites toward specific, evidence-backed prose in your own voice. It improves writing and is not a way to hide AI use.

### Can I use this for an NIH grant?

You can use it to help draft and check one. [`research-grants`](/skills/research-grants)
covers NIH and many other funders, [`data-management-sharing-plan`](/skills/data-management-sharing-plan)
prepares the data management and sharing plan, [`fellowship-applications`](/skills/fellowship-applications)
covers NIH F and K awards, and [`funder-opportunity-search`](/skills/funder-opportunity-search)
finds open calls. Funder rules change, so the skills keep page limits and deadlines in dated files and tell the agent to
check the funder's current page. You still need to read the current funding announcement, and funders set their own
rules on AI use in applications. The skills do not submit anything or predict whether you will be funded.

### Do I need to know how to code?

No. You install with one command and then ask your agent in plain language. Some skills run Python or R scripts for you.
You do not need to read them, but you should read the report they produce.

### Can it help with an ethics (IRB) application?

It can draft the application and a plain-language consent form and check them against a list of required parts
([`irb-ethics-application`](/skills/irb-ethics-application)). It cannot approve anything.
Your ethics board decides, and you must use your institution's current forms and rules.

### Can it help with a systematic review or meta-analysis?

Yes. [`systematic-review-prisma`](/skills/systematic-review-prisma) covers the protocol, search
strings, deduplication, screening and the PRISMA 2020 flow diagram. [`meta-analysis`](/skills/meta-analysis)
pools results and checks heterogeneity and small-study effects. See the [review guide](/guides/systematic-review).

### A skill I used is gone after the update. What do I do?

It was probably renamed or folded into another skill in 2.0. Look it up in the
[old-name table](https://github.com/KalarisLabs/research-agent-skills/blob/main/RELEASE_NOTES/v2.0.0.md#full-old-name-to-new-skill-table). `research-agent-skills install <old-name>`
installs the successor automatically.

### Is this allowed by journals and universities?

Most publishers allow AI assistance with disclosure and forbid AI authorship, and universities set their own rules for theses.
Check the current policy of your venue or institution. `reproducibility-statement` covers disclosure statements.

### Does anything leave my computer?

Skills are local files. Some scripts query public scholarly APIs (Crossref, OpenAlex, arXiv, PubMed) or services
you configure with your own key. Allowed domains are reviewed. The installer has no telemetry. Your agent's own data
handling is governed by its provider.

### Which skills should I install?

Start with `npx skills add KalarisLabs/research-agent-skills` and choose the skills for your research task.
Installing everything works but places every skill description in your agent's context.

### Is there an npm package?

No. `npx skills` is the open skills.sh CLI, which installs straight from the GitHub repository. There is no
`research-agent-skills` package on the npm registry, and any package using that name is not ours. Other ways to
install are the Claude Code plugin marketplace, `gh skill install` and the checksum-verified `install.sh` and
`install.ps1` scripts ([installation guide](/getting-started/installation)).

### How do you know the skills are any good?

Every skill is scored by a static rubric, a trigger-routing benchmark and with-vs-without-skill task evaluations,
and the citation and slop tools have their own benchmarks. See [Benchmarks and quality](/reference/benchmarks).

### How do I cite this project?

Use GitHub's "Cite this repository" button (from `CITATION.cff`) or the BibTeX in the README.
