---
title: "From a Zotero library to a checked bibliography"
sidebarTitle: "Zotero to checked bibliography"
description: Export a Zotero collection as BibTeX, lint it, then check every entry against Crossref, OpenAlex and arXiv.
---

# From a Zotero library to a checked bibliography

Most researchers keep their references in Zotero, and fake or wrong references are what worries them most about AI help. Three skills cover this together:

- `pyzotero` exports a collection as BibTeX.
- `bibtex-hygiene` lints the file.
- `citation-verification` checks every entry against Crossref, OpenAlex and arXiv.

This page runs the three on the test file `benchmarks/citation_verification/demo/refs.bib`, so you can repeat it. It uses real output.

## 1. Export one collection with pyzotero

Store the API key in an environment variable; do not paste it into the chat.

```bash
export ZOTERO_API_KEY="..."   # or set it in your shell profile
```

```python
from pyzotero import zotero
zot = zotero.Zotero(library_id, "user", api_key=__import__("os").environ["ZOTERO_API_KEY"])
zot.add_parameters(format="bibtex")
db = zot.top(limit=50)
import bibtexparser
with open("refs.bib", "w") as f:
    bibtexparser.dump(db, f)
```

See `skills/pyzotero/references/exports.md` for CSL-JSON, RIS and other formats.

## 2. Lint the file

```bash
python skills/bibtex-hygiene/scripts/bib_lint.py refs.bib
```

Real output:

```
error   jumper2021 (line 6) [duplicate-work] same DOI as 'lecun2015'
warning jumper2021 (line 6) [title-case] protect capitals with braces so styles keep them: AlphaFold

4 entries: 1 errors, 1 warnings, 0 info
```

Write a normalized copy with safe fixes only:

```bash
python skills/bibtex-hygiene/scripts/bib_lint.py refs.bib --fix clean.bib
```

The duplicate DOI and the unprotected capital stay; fix those by hand in Zotero.

## 3. Check every entry

```bash
python skills/citation-verification/scripts/verify_citations.py clean.bib --json report.json
```

Real output:

```
OK   lecun2015: verified
FAIL okafor2024: doi-not-found
       - DOI 10.1038/s42256-024-99999-9 does not resolve in Crossref, DataCite or OpenAlex
FAIL jumper2021: mismatch
       - DOI points to a different work: 'Deep learning' (similarity 0.14)
       - year 2021 but record says 2015
       - first author 'jumper' but record says 'lecun'
RETR wakefield1998: retracted
       - RETRACTED: record carries a retraction notice (notice DOI 10.1016/s0140-6736(10)60175-4, source retraction-watch); do not cite as support

4 checked: 1 verified, 3 need attention
```

Add `--annotate` to write the status into the BibTeX file.

## 4. Read the report

- `verified`: the DOI, title, year and first author match the scholarly record. Safe to cite.
- `doi-not-found`: the DOI does not resolve. Either the DOI is wrong or the paper does not exist. Check in Zotero.
- `mismatch`: the DOI points to a different paper. Fix the entry or remove it.
- `retracted`: the paper carries a retraction notice. Do not cite it as support.

Then fix the bad entries in Zotero and re-export.

## 5. One prompt for an agent

> Export my "Thesis" collection from Zotero to `refs.bib`, lint it with bibtex-hygiene, check every entry with citation-verification, and tell me which entries to fix by hand.

Install the three skills:

```bash
npx skills add KalarisLabs/research-agent-skills --skill pyzotero
npx skills add KalarisLabs/research-agent-skills --skill bibtex-hygiene
npx skills add KalarisLabs/research-agent-skills --skill citation-verification
```

## What the checks cannot catch

A real paper cited for a claim it does not make. The checks confirm that the reference exists and matches its record; they do not read the paper. You still have to check that the citation supports the sentence. See [check-if-a-doi-is-real](/guides/check-if-a-doi-is-real).