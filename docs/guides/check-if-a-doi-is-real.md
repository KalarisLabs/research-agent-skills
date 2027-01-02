---
title: How to check if a DOI is real | Research Agent Skills
description: Check whether a DOI exists, whether it belongs to the paper you are citing, and whether that paper was retracted. By hand for one DOI, or with a free script for a whole .bib file.
---

# How to check if a DOI is real

Open `https://doi.org/` followed by the DOI. If the page says **DOI Not Found**, the DOI is not registered. If a paper
opens, compare its title, first author and year with your reference, because an invented reference can carry the real
DOI of another paper.

## Three checks for each reference

1. **Does the DOI exist?** Look it up at [doi.org](https://doi.org). Copying errors are common, such as a full stop or
   bracket at the end, so remove those before you decide that a DOI is fake.
2. **Is it the right paper?** Compare the title, first author and year.
3. **Was the paper retracted?** Look for a notice on the publisher's page, or search
   [Crossref](https://search.crossref.org), which includes Retraction Watch data.

## Check a whole reference list

The `citation-verification` skill runs these checks on every entry in a `.bib` file. Install it, then ask your AI agent
to "check every reference in refs.bib":

```bash
npx skills add KalarisLabs/research-agent-skills --skill citation-verification
```

You can also run the script without an AI agent. It needs Python 3.9 or newer and nothing else:

```bash
curl -O https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/skills/citation-verification/scripts/verify_citations.py
python3 verify_citations.py refs.bib
python3 verify_citations.py --doi 10.1038/nature14539
```

This is what it reports for a list of four references, one of them correct
([input and full report](https://github.com/KalarisLabs/research-agent-skills/tree/main/benchmarks/citation_verification/demo)):

| Reference | Result |
|---|---|
| A real paper with the right DOI | `verified` |
| A DOI that nobody registered | `doi-not-found` |
| A real DOI that belongs to a different paper | `mismatch` |
| A retracted paper | `retracted` |

If your references live in Zotero, [From a Zotero library to a checked bibliography](/guides/zotero-to-checked-bibliography)
shows the whole path: export, clean, check, and what to fix in Zotero for each result.

## Check on every change

If your paper is in a GitHub repository, the
[Check references action](https://github.com/KalarisLabs/research-agent-skills/tree/main/actions/check-references) runs
the same checks on each pull request. Run it on a schedule too, because papers can be retracted after you cite them.

## What these checks cannot tell you

- **A missing record is not proof of a fake.** Many books, reports, theses and web pages have no DOI.
- **A real paper may not support your sentence.** Open it and read the part you are citing.
- **Our own test is small.** On 21 labeled references, the script passed all 11 correct ones and flagged all 10 bad
  ones. See [benchmarks](/reference/benchmarks).
