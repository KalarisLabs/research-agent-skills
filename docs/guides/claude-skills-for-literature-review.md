---
title: Claude skills for a literature review | Research Agent Skills
description: Which free agent skills to install for a literature review in Claude Code, Codex or Cursor, what each one does, and the steps to follow from search to checked references.
---

# Claude skills for a literature review

Install three skills to start: `literature-review` to plan and write the review, `paper-lookup` to find papers, and
`citation-verification` to check that every reference is real.

```bash
npx skills add KalarisLabs/research-agent-skills --skill literature-review paper-lookup citation-verification
```

They are free and also work in Codex, Cursor and other agents that read the open Agent Skills format.

## Which skill for which job

| You want to | Skill |
|---|---|
| Plan, search and write a narrative or scoping review | [`literature-review`](/skills/literature-review) |
| Find papers and their records | [`paper-lookup`](/skills/paper-lookup) |
| Run a systematic review with a PRISMA flow diagram | [`systematic-review-prisma`](/skills/systematic-review-prisma) |
| Combine effect sizes across studies | [`meta-analysis`](/skills/meta-analysis) |
| Ask questions across your own PDFs | [`paper-corpus-rag`](/skills/paper-corpus-rag) |
| Check that references exist and are not retracted | [`citation-verification`](/skills/citation-verification) |

If a journal or your supervisor asks for a **systematic** review, start with `systematic-review-prisma`. It has stricter
steps for the protocol, screening and reporting. See the [systematic review guide](/guides/systematic-review).

## Steps

1. **Set the question.** Ask: "Help me narrow this topic to a review question and list what to include and exclude."
2. **Search.** Ask: "Find papers on this question and record each search, its date and the number of results."
3. **Screen.** Read the abstracts yourself. The agent can sort and summarize, but you decide what stays.
4. **Read and take notes.** Ask the agent to quote the sentence behind each note, so that you can check it.
5. **Write by theme.** Ask for a comparison of findings and disagreements, not one paragraph per paper.
6. **Check the references.** Ask: "Check every reference in refs.bib." Fix or remove anything that is not verified.

## Limits

An agent can miss papers behind paywalls or outside the databases it searched, and it can misread a paper. Search at
least one database yourself, and read every paper that your conclusions depend on.
