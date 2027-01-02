---
title: Press kit | Research Agent Skills
description: Short descriptions, checked numbers, images and limitations for anyone writing or posting about Research Agent Skills by Kalaris Labs.
---

# Press kit

Everything here may be quoted or reused with a link to the [repository](https://github.com/KalarisLabs/research-agent-skills).

## Descriptions

**One line**

> Research Agent Skills: 250 agent skills that help Claude Code, Codex, Cursor and other AI agents do scientific research, from catching fake citations to writing papers. Free and open source.

**Short paragraph**

> Research Agent Skills is a free, MIT-licensed library of 250 skills for AI agents. The skills cover literature reviews, citation checks, statistics, grant proposals and journal formatting. They use the open Agent Skills format, so they work in Claude Code, Codex, Cursor, Antigravity, GitHub Copilot, Kiro, OpenCode, Windsurf, Factory Droid and other compatible agents.

**Install command**

```bash
npx skills add KalarisLabs/research-agent-skills
```

## Checked numbers

| Claim | Source and limits |
|---|---|
| 250 skills | [catalog/skills.json](https://github.com/KalarisLabs/research-agent-skills/blob/main/catalog/skills.json), version 2.0.0 |
| Citation checker passed 11 of 11 correct references and flagged all 10 bad ones | [21 labeled references](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/results/citation-verification.json), a small sample |
| Answers with a skill beat answers without one on 21 of 23 tasks | [Pilot](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/results/task-evals-pilot-haiku.json) in which one small model answered and judged |

Please do not write that the skills prevent every fabricated citation, replace researchers, or are proven to improve
published research. None of that has been tested.

## Images

- [Demo GIF, 1200 x 675](https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/citation-verification-demo.gif): the citation checker finds an invented DOI, a DOI for the wrong paper and a retracted paper. The results come from a real run, with the pacing edited.
- Wordmark, transparent SVG: [for light backgrounds](https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/research-agent-skills-wordmark-light.svg), [for dark backgrounds](https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/research-agent-skills-wordmark-dark.svg)

## Badge

If a paper, thesis or tool used the skills, you can say so with this badge. It links to the repository.

[![Made with Research Agent Skills](https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/badges/made-with-research-agent-skills.svg)](https://github.com/KalarisLabs/research-agent-skills)

Markdown:

```markdown
[![Made with Research Agent Skills](https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/badges/made-with-research-agent-skills.svg)](https://github.com/KalarisLabs/research-agent-skills)
```

HTML:

```html
<a href="https://github.com/KalarisLabs/research-agent-skills"><img src="https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/PUBLIC/badges/made-with-research-agent-skills.svg" alt="Made with Research Agent Skills"></a>
```

Projects that use the skills are listed on the [showcase](/guides/showcase) page.

## Links and contact

[Skill catalog](https://skills.kalarislabs.com) · [Documentation](https://docs.kalarislabs.com/research-agent-skills) ·
[Release notes](https://github.com/KalarisLabs/research-agent-skills/tree/main/RELEASE_NOTES) ·
[Questions](https://github.com/KalarisLabs/research-agent-skills/discussions)

Created by Sayan Chowdhury at [Kalaris Labs](https://kalarislabs.com).
