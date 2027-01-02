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

## Before you start

The lint and verification scripts live in this repository, so run every command from a copy of it. You need
Python 3.11 or newer (pyzotero 1.18 does not install on older versions), and `-U` upgrades an older pyzotero, whose
BibTeX export works differently:

```bash
git clone https://github.com/KalarisLabs/research-agent-skills.git
cd research-agent-skills
pip install -U "pyzotero>=1.18"
```

Save the export script below in the same folder.

## 1. Export a collection from Zotero

You need your library ID and, for a private library, an API key:

- **Library ID.** For your own library it is your numeric user ID, shown on
  [zotero.org/settings/keys](https://www.zotero.org/settings/keys) (not your username). For a group, it is the number
  in the group's URL.
- **API key.** Create one on the same page, with read access only. Keep it out of the chat with your AI agent: store it in
  an environment variable and let the script read it from there.

```bash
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
zot.add_parameters(format="bibtex", limit=100)  # the API sends at most 100 items per request
first_page = zot.collection_items_top(collection) if collection else zot.top()
db = zot.everything(first_page)  # follows the next-page links until every item is fetched

with open("refs.bib", "w", encoding="utf-8") as f:
    f.write(db.text)
print(f"wrote {len(db.entries)} entries to refs.bib")
```

A collection key is the 8-character code at the end of the collection's URL on zotero.org, or from
`zot.collections()`. The Zotero API sends at most 100 items per request, so the script asks for pages of 100 and
`zot.everything()` follows them until the whole library or collection is in `refs.bib`. The example group has no
collections, so this exports all 24 of its top-level items. With a collection key, for example
`python export_zotero.py 700 group WDFGC956` on another public group, it exports only that collection (6 items there).

```text
$ python export_zotero.py 100 group
wrote 24 entries to refs.bib
```

## 2. Clean the BibTeX file

```bash
python skills/bibtex-hygiene/scripts/bib_lint.py refs.bib
```

```text
warning rogers_youve_2008 (line 94) [doi-url] store the bare DOI '10.1080/10304310802311618', not a URL/prefix
warning connell_vicarious_2003 (line 232) [doi-url] store the bare DOI '10.1080/14616680320001722319', not a URL/prefix

24 entries: 0 errors, 2 warnings, 0 info
```

Two DOI fields carry a prefix (`doi:10.1080/...`) instead of the bare DOI. `--fix` writes a cleaned copy and leaves `refs.bib` as it
was:

```bash
python skills/bibtex-hygiene/scripts/bib_lint.py refs.bib --fix clean.bib
```

In `clean.bib` they now read `doi = {10.1080/10304310802311618}` and `doi = {10.1080/14616680320001722319}`. The linter still prints the findings for the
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
FAIL mansvelt_geographies_2009: not-found
       - no matching record in Crossref, OpenAlex or arXiv (possible fabricated or grey-literature reference)
DOI+ kubacki_jazz_2008: found-add-doi
       + add doi = {10.1108/09596110810873516}
DOI+ kong_popular_1995: found-add-doi
       + add doi = {10.1177/030913259501900202}
OK   ingham_hearing_1999: verified
DOI+ gibson_place_2009: found-add-doi
       + add doi = {10.5130/tfc.v4i1.1060}
OK   frith_music_2002: verified
OK   cresswell_you_2006: verified
DOI+ cottrell_music_2002: found-add-doi
       + add doi = {10.1080/09681220208567339}
OK   connell_vicarious_2003: verified
DOI+ cohen_sounding_1995: found-add-doi
       + add doi = {10.2307/622974}
??   carroll_j._you_2000: uncertain
       - title matches but first author 'j' vs record 'carroll'
DOI+ bennett_going_1997: found-add-doi
       + add doi = {10.1017/s0261143000000714}
OK   anderson_practices_2005: verified
OK   anderson_recorded_2004: verified

24 checked: 19 verified, 5 need attention
```

The summary counts `found-add-doi` as passing, because the paper was found: 12 `verified` plus 7 `found-add-doi` make
the 19. The 5 that need attention are the 3 `uncertain`, the `mismatch` and the `not-found`.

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
| `found-add-doi` | No DOI in your entry, but one record matches | Check that it is the same paper, then paste the DOI into Zotero's DOI field. If the line also says `retraction check skipped (lookup failed)`, run the check again before you rely on it |
| `uncertain` | Something matches and something does not, or no record was found | Look at the named field. In the example, Zotero holds "Valentine G." in the last-name box with an empty first name, so BibTeX reads the surname as "G". Split it into last name "Valentine" and first name "G." |
| `mismatch` | The DOI belongs to a record with a different title, author or year | Open `https://doi.org/` plus the DOI and compare. In the example the author and journal match, and the Crossref record's title is only the journal section name, "cultural geographies in practice". The DOI is probably right; the record is incomplete. An invented reference that borrows another paper's DOI looks the same, so always check by hand |
| `doi-not-found` | No registry knows the DOI | Look for a typo first. If the paper exists, find its DOI on the publisher's page; if you cannot find the paper at all, remove it |
| `not-found` | No DOI in your entry, and no search result matches | Search for the title yourself before you drop it. In the example, `mansvelt_geographies_2009` is a real paper (DOI `10.1177/0309132508094080`) that the title search did not return; books, chapters and theses without a DOI also land here |
| `retracted` | The paper carries a retraction notice | Do not cite it as support. If you discuss it, say that it was retracted |

The [DOI guide](/guides/check-if-a-doi-is-real) shows the same checks on four deliberately bad references, including an
invented paper and a retracted one. You can repeat steps 2 and 3 on that file,
[`benchmarks/citation_verification/demo/refs.bib`](https://github.com/KalarisLabs/research-agent-skills/blob/main/benchmarks/citation_verification/demo/refs.bib).

## 5. Let your agent do it

Save `export_zotero.py` from step 1 in your working folder, then install the three skills:

```bash
npx skills add KalarisLabs/research-agent-skills --skill pyzotero bibtex-hygiene citation-verification
```

Then ask:

```text
Export my Zotero collection <collection key> from library <library ID> (user library) to refs.bib by running
export_zotero.py (saved from step 1 of this guide). Use that script, not the pyzotero skill's BibTeX example: the script follows every page and writes the BibTeX text as Zotero sent it.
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
