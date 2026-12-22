---
title: "lean4-formalization — AI agent skill for mathematics and formal methods"
description: "Formalize a mathematical statement or proof in Lean 4 with Mathlib and report it as proved only when a build gate passes, with no sorry, admit, custom axiom…"
keywords: ["lean4", "mathlib", "theorem proving", "formalization", "lake", "sorry", "axioms", "formal verification"]
---

# `lean4-formalization`

**Category:** [mathematics-and-formal-methods](/skills#mathematics-and-formal-methods) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** lean4, mathlib, theorem proving, formalization, lake, sorry, axioms, formal verification

## When to use it

Formalize a mathematical statement or proof in Lean 4 with Mathlib and report it as proved only when a build gate passes, with no sorry, admit, custom axiom or native_decide behind it. Use when someone asks to formalize a theorem in Lean, write or repair a Lean 4 proof, audit a .lean file for sorry, check

## Example requests

Ask your agent in plain language, for example:

- *"Formalize in Lean 4 with Mathlib: the sum of two even natural numbers is even. Tell me when it is proved."*
- *"Here is my Foo.lean. It compiles. Can you confirm the proofs are complete?"*
- *"Prove 123456789 * 987654321 = 121932631112635269 in Lean using native_decide, it is fastest."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill lean4-formalization

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills lean4-formalization
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `mathematics-and-formal-methods` category with `/plugin install mathematics-and-formal-methods@research-agent-skills`.

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/lean4-formalization/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
