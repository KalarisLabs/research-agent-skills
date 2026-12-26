# Check references

A GitHub Action that checks every reference in your `.bib` files. It looks each one up in Crossref, DataCite,
OpenAlex, arXiv and PubMed, and reports DOIs that do not exist, DOIs that point to a different paper, and retracted
papers. It runs on your own runner and needs no account or API key.

## Add it to a paper repository

Save this as `.github/workflows/references.yml`:

```yaml
name: References
on:
  pull_request:
    paths: ["**.bib"]
  schedule:
    - cron: "0 6 1 * *" # monthly, because papers can be retracted after you cite them
  workflow_dispatch:

permissions:
  contents: read

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: KalarisLabs/research-agent-skills/actions/check-references@main
```

`@main` follows the newest version. To fix the version, replace `main` with a full commit SHA.

## Settings

| Input | Default | Meaning |
|---|---|---|
| `files` | `**/*.bib` | Files to check, one pattern per line |
| `fail-on` | `problems` | `problems` fails on wrong, missing or retracted references; `retracted` fails only on retractions; `never` only reports |
| `badge-file` | empty | Where to write badge data, for example `.github/references.json` |
| `mailto` | empty | Optional contact address for Crossref's faster service. It is sent to Crossref |

Outputs: `checked`, `verified` and `problems`.

## Results

| Result | Meaning | Fails the job by default |
|---|---|---|
| `verified`, `found-add-doi` | A matching record exists | No |
| `mismatch` | The DOI or ID belongs to a different work, or the year or author differs | Yes |
| `doi-not-found`, `id-not-found`, `not-found` | No record was found | Yes |
| `retracted` | The record carries a retraction notice | Yes |
| `uncertain`, `unverifiable`, `error` | The check could not decide, for example because a service was down | No, shown as a warning |

Books, reports, theses and web pages are often missing from these databases, so `not-found` does not prove that a
reference is invented. A match does not prove that the work supports your claim.

## Badge

Set `badge-file`, commit the file it writes, and add this to your README with your own owner, repository and branch:

```markdown
[![references checked](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/OWNER/REPO/main/.github/references.json)](https://github.com/KalarisLabs/research-agent-skills/tree/main/actions/check-references)
```

The badge shows how many references matched and the date, such as `41/42 on 2027-01-10`. It changes only when you commit
a new file. Badges load from GitHub's raw files, so they work only for public repositories.

This action uses the [`citation-verification`](../../skills/citation-verification/SKILL.md) skill, which you can also
run on your own computer or through an AI agent.
