---
title: "From a Zotero library to a checked bibliography | Research Agent Skills"
sidebarTitle: "Zotero to checked bibliography"
description: Export a Zotero collection to BibTeX, clean it, and check every reference against Crossref, OpenAlex and arXiv with three free skills. Each step shows the command and its real output.
---

# From a Zotero library to a checked bibliography

Three skills cover the path from your Zotero library to a reference list you can trust:

1. `pyzotero` exports a collection as BibTeX.
2. `bibtex-hygiene` finds and fixes formatting problems.
3. `citation-verification` checks every entry against Crossref, DataCite, OpenAlex and arXiv, and flags retracted papers.

The outputs on this page are copied from real runs on 2 January 2027, with pyzotero 1.18.0 and Python 3.12. The example
library is the public Zotero group [Geography and Music](https://www.zotero.org/groups/100) (group 100), so you can
repeat every step without an account.

## 1. Export a collection from Zotero

You need your library ID and, for a private library, an API key:

- **Library ID.** For your own library it is your numeric user ID, shown on
  [zotero.org/settings/keys](https://www.zotero.org/settings/keys) (not your username). For a group, it is the number
  in the group's URL.
- **API key.** Create one on the same page, with read access only. Keep it out of the chat with your AI agent: store it in
  an environment variable and let the script read it from there.

```bash
pip install pyzotero
export ZOTERO_API_KEY=...        # PowerShell: $env:ZOTERO_API_KEY = "..."
```

Save this as `export_zotero.py`:

```python
"""Export a Zotero library, or one collection of it, to refs.bib.

    python export_zotero.py LIBRARY_ID LIBRARY_TYPE [COLLECTION_KEY]

LIBRARY_TYPE is "user" or "group". The API key is read from the ZOTERO_API_KEY
environment variable; a public group library can be read without one.
"""
import os
import sys

from pyzotero import zotero

library_id, library_type = sys.argv[1], sys.argv[2]
collection = sys.argv[3] if len(sys.argv) > 3 else None

zot = zotero.Zotero(library_id, library_type, os.environ.get("ZOTERO_API_KEY"))
zot.add_parameters(format="bibtex", limit=10)
db = zot.collection_items_top(collection) if collection else zot.top()

with open("refs.bib", "w", encoding="utf-8") as f:
    f.write(db.text)
print(f"wrote {len(db.entries)} entries to refs.bib")
```

A collection key is the 8-character code at the end of the collection's URL on zotero.org, or from
`zot.collections()`. Raise `limit` for a larger collection (the API returns at most 100 items per request). The example
group has no collections, so this exports its first 10 top-level items. With a collection key, for example
`python export_zotero.py 700 group WDFGC956` on another public group, it exports only that collection (6 items there):

```text
$ python export_zotero.py 100 group
wrote 10 entries to refs.bib
```

## 2. Clean the BibTeX file

```bash
python skills/bibtex-hygiene/scripts/bib_lint.py refs.bib
```

```text
warning rogers_youve_2008 (line 95) [doi-url] store the bare DOI '10.1080/10304310802311618', not a URL/prefix

10 entries: 0 errors, 1 warnings, 0 info
```

The DOI field says `doi:10.1080/...` instead of the bare DOI. `--fix` writes a cleaned copy and leaves `refs.bib` as it
was:

```bash
python skills/bibtex-hygiene/scripts/bib_lint.py refs.bib --fix clean.bib
```

In `clean.bib` the field now reads `doi = {10.1080/10304310802311618}`. The linter still prints the findings for the
original file, and it exits with 1 while any finding is left, so a script can stop on it.

## 3. Check every reference

```bash
python skills/citation-verification/scripts/verify_citations.py clean.bib --json report.json --annotate
```

```text
OK   wood_art_2007: verified
OK   wood_instrumental_2004: verified
??   valentine_g._creating_1995: uncertain
       - title matches but first author 'g' vs record 'valentine'
OK   smith_performing_2000: verified
OK   smith_beyond_1997: verified
??   shankar_a._lost_2000: uncertain
       - title matches but first author 'a' vs record 'shankar'
OK   saldanha_trance_2005: verified
OK   rogers_youve_2008: verified
FAIL revill_cultural_2004: mismatch
       - DOI points to a different work: 'cultural geographies in practice' (similarity 0.45)
DOI+ permezel_negotiating_2007: found-add-doi
       + add doi = {10.1111/j.1745-5871.2007.00475.x}
annotated clean.bib

10 checked: 7 verified, 3 need attention
```

`report.json` holds the same results for scripts. `--annotate` puts a comment above each entry that needs attention in
`clean.bib`, for example:

```bibtex
% UNVERIFIED (mismatch): DOI points to a different work: 'cultural geographies in practice' (similarity 0.45)
@article{revill_cultural_2004,
```

## 4. Read the report and fix Zotero

Fix problems in Zotero, not only in the `.bib` file, or the next export brings them back.

| Status | Meaning | What to do |
|---|---|---|
| `verified` | The DOI exists and its record matches the title, first author and year | Nothing |
| `found-add-doi` | No DOI in your entry, but one record matches | Check that it is the same paper, then paste the DOI into Zotero's DOI field |
| `uncertain` | Something matches and something does not, or no record was found | Look at the named field. In the example, Zotero holds "Valentine G." in the last-name box with an empty first name, so BibTeX reads the surname as "G". Split it into last name "Valentine" and first name "G." |
| `mismatch` | The DOI belongs to a record with a different title, author or year | Open `https://doi.org/` plus the DOI and compare. In the example the author and journal match, and the Crossref record's title is only the journal section name, "cultural geographies in practice". The DOI is probably right; the record is incomplete. An invented reference that borrows another paper's DOI looks the same, so always check by hand |
| `doi-not-found` | No registry knows the DOI | Look for a typo first. If the paper exists, find its DOI on the publisher's page; if you cannot find the paper at all, remove it |
| `retracted` | The paper carries a retraction notice | Do not cite it as support. If you discuss it, say that it was retracted |

The [DOI guide](/guides/check-if-a-doi-is-real) shows the same checks on four deliberately bad references, including an
invented paper and a retracted one. You can repeat steps 2 and 3 on that file,
[`benchmarks/citation_verification/demo/refs.bib`](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/citation_verification/demo/refs.bib).

## 5. Let your agent do it

Install the three skills:

```bash
npx skills add KalarisLabs/research-agent-skills --skill pyzotero bibtex-hygiene citation-verification
```

Then ask:

```text
Export my Zotero collection <collection key> from library <library ID> (user library) to refs.bib with pyzotero.
The API key is in the ZOTERO_API_KEY environment variable; do not print it. Lint the file with bibtex-hygiene and
write the fixed copy to clean.bib. Then check every entry in clean.bib with citation-verification, and give me a
table of the entries that are not verified, with what I should change in Zotero for each.
```

## What these checks cannot catch

- **A real paper cited for a claim it does not make.** The script checks that the reference exists and matches its
  record, not what the paper says. Open it and read the part you cite.
- **A missing record is not proof of a fake.** Many books, chapters, reports and theses have no DOI, and some records
  are incomplete, as the `mismatch` above shows.
- **Retractions after you check.** Check again before you submit.
