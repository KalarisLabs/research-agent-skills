#!/usr/bin/env python3
"""Audit references in recent preprints: do the DOIs resolve, match the cited title, and avoid retracted papers?

Samples preprints from Crossref (Research Square, bioRxiv, medRxiv), takes up to --per-paper references that carry a
DOI supplied by the preprint server, and checks each one against Crossref and the doi.org handle service.

Usage:
    uv run benchmarks/reference_audit/run.py --refs 1000 --json summary.json --hits hits.json

The summary holds totals only. The hits file lists each flagged reference for checking by hand; it can identify the
preprint, so do not publish it. Every hit is a candidate, not a finding, until a person has checked it.

Crossref draws the sample at random, so a second run gives a different sample and slightly different totals.
Exit codes: 0 finished, 1 too few references or a lookup failed.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
import urllib.error
import urllib.parse
from datetime import UTC, date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "citation-verification" / "scripts"))
from verify_citations import RETRACTION_TYPES, crossref_notices, http_json, norm, similarity  # noqa: E402

API = "https://api.crossref.org/works"
SERVERS = {"10.21203": "Research Square", "10.64898": "bioRxiv and medRxiv"}
TITLE_LOW = 0.60
BATCH = 20
SAMPLE = 40  # a preprint record carries its whole reference list, so large samples time out
FIELDS = "DOI,title,updated-by"
PAUSE = 1.0  # Crossref allows one search per second, one at a time, without a contact address


def lookup(url: str) -> dict | None:
    """Fetch JSON, waiting and retrying on a timeout. Returns None when the record does not exist."""
    for attempt in range(4):
        try:
            time.sleep(PAUSE)
            return http_json(url)
        except TimeoutError:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))
    return None


def crossref(query: dict) -> list[dict]:
    """Return the works that match a Crossref query."""
    got = lookup(f"{API}?{urllib.parse.urlencode(query)}")
    return got["message"]["items"] if got else []


def pick_references(preprints: list[dict], per_paper: int, limit: int, rng: random.Random) -> list[dict]:
    """Choose references whose DOI came from the preprint server, not from Crossref's own matching."""
    picked = []
    for paper in preprints:
        refs = [r for r in paper.get("reference", []) if r.get("DOI") and r.get("doi-asserted-by") == "publisher"]
        for r in rng.sample(refs, min(per_paper, len(refs))):
            picked.append({"paper": paper["DOI"], "posted": _date(paper.get("posted")), "doi": r["DOI"].strip().lower(),
                           "title": r.get("article-title", ""), "raw": r.get("unstructured", "")})
    return picked[:limit]


def _date(field: dict | None) -> str:
    """Return a Crossref date as ISO text, padding a missing month or day with 1."""
    parts = ((field or {}).get("date-parts") or [[None]])[0]
    return date(*(list(parts) + [1, 1])[:3]).isoformat() if parts and parts[0] else ""


def classify(ref: dict, record: dict | None, resolves: bool) -> list[str]:
    """Return the problems found for one reference; an empty list means none."""
    if not resolves:
        return ["doi-does-not-resolve"]
    if record is None:
        return []
    problems = []
    if any(n["type"] in RETRACTION_TYPES for n in crossref_notices(record)):
        problems.append("retracted")
    real = " ".join(record.get("title") or [])
    if ref["title"] and real:
        cited, found = norm(ref["title"]), norm(real)
        contained = cited in found or found in cited or found in norm(ref["raw"])
        if not contained and similarity(ref["title"], real) < TITLE_LOW:
            problems.append("title-differs")
    return problems


def fetch_batch(dois: list[str]) -> list[dict]:
    """Fetch one batch. Crossref rejects a whole batch over one malformed DOI, so split it and leave that DOI out."""
    try:
        return crossref({"filter": ",".join(f"doi:{d}" for d in dois), "rows": BATCH, "select": FIELDS})
    except urllib.error.HTTPError as exc:
        if exc.code != 400:
            raise
    half = len(dois) // 2
    return fetch_batch(dois[:half]) + fetch_batch(dois[half:]) if half else []


def fetch_records(dois: list[str]) -> dict[str, dict]:
    """Fetch Crossref records in batches. A comma would split the filter, so a DOI with one is left as not found."""
    found: dict[str, dict] = {}
    plain = [d for d in dois if "," not in d]
    for i in range(0, len(plain), BATCH):
        for item in fetch_batch(plain[i:i + BATCH]):
            found[item["DOI"].lower()] = item
        print(f"looked up {min(i + BATCH, len(plain))} of {len(plain)} DOIs", file=sys.stderr, flush=True)
    return found


def settle(doi: str) -> tuple[bool | None, dict | None]:
    """Decide a DOI that the batches missed: (registered with any agency, Crossref record). None means undecided."""
    quoted = urllib.parse.quote(doi, safe="/")
    try:
        got = lookup(f"https://doi.org/api/handles/{quoted}")
        if not got or got.get("responseCode") != 1:
            return False, None
        record = lookup(f"{API}/{urllib.parse.quote(doi, safe='')}")
        return True, record["message"] if record else None
    except (urllib.error.URLError, TimeoutError):
        return None, None


def main() -> int:
    """Run the command-line interface."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refs", type=int, default=1000)
    ap.add_argument("--per-paper", type=int, default=5)
    ap.add_argument("--since", default="2026-09-01")
    ap.add_argument("--until", default="2026-12-20")
    ap.add_argument("--seed", type=int, default=20261227, help="chooses references within a paper, not the papers")
    ap.add_argument("--json", metavar="PATH")
    ap.add_argument("--hits", metavar="PATH")
    args = ap.parse_args()

    refs: list[dict] = []
    rng = random.Random(args.seed)  # noqa: S311 - sampling, not cryptography
    try:
        for n, prefix in enumerate(SERVERS):
            papers: dict[str, dict] = {}
            filters = (f"type:posted-content,has-references:true,prefix:{prefix},"
                       f"from-posted-date:{args.since},until-posted-date:{args.until}")
            share = args.refs // len(SERVERS) + (n < args.refs % len(SERVERS))
            got: list[dict] = []
            for _ in range(12):
                for item in crossref({"filter": filters, "sample": SAMPLE}):
                    base = re.sub(r"/v\d+$", "", item["DOI"])  # versions of one preprint count once
                    papers.setdefault(base, item)
                got = pick_references(list(papers.values()), args.per_paper, share, rng)
                print(f"{SERVERS[prefix]}: {len(got)} references, {len(papers)} preprints", file=sys.stderr, flush=True)
                if len(got) >= share:
                    break
            refs += got
        records = fetch_records(sorted({r["doi"] for r in refs}))
        exists: dict[str, bool | None] = {d: True for d in records}
        missed = sorted({r["doi"] for r in refs} - records.keys())
        for done, d in enumerate(missed, 1):
            exists[d], record = settle(d)
            if record:
                records[d] = record
            print(f"settled {done} of {len(missed)} DOIs", file=sys.stderr, flush=True)
    except (urllib.error.URLError, TimeoutError, TypeError) as exc:
        print(f"error: lookup failed: {exc}", file=sys.stderr)
        return 1

    summary = {"checked_on": datetime.now(UTC).date().isoformat(), "posted_between": [args.since, args.until],
               "per_paper_maximum": args.per_paper, "servers": {}}
    hits = []
    for prefix, name in SERVERS.items():
        group = [r for r in refs if r["paper"].startswith(prefix)]
        counts = {"doi-does-not-resolve": 0, "retracted": 0, "title-differs": 0}
        for r in group:
            if exists[r["doi"]] is None:
                continue
            record = records.get(r["doi"])
            for problem in classify(r, record, exists[r["doi"]]):
                counts[problem] += 1
                notices = crossref_notices(record) if record else []
                hits.append({**r, "problem": problem, "found_title": " ".join((record or {}).get("title") or []),
                             "notices": notices})
        summary["servers"][name] = {
            "preprints": len({r["paper"] for r in group}), "references": len(group),
            "with_title": sum(bool(r["title"]) for r in group),
            "undecided": sum(exists[r["doi"]] is None for r in group), "candidates": counts}
    print(json.dumps(summary, indent=2))
    for path, data in ((args.json, summary), (args.hits, hits)):
        if path:
            Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    undecided = sum(exists[r["doi"]] is None for r in refs)
    if undecided:
        print(f"error: {undecided} lookups failed; run again before using these totals", file=sys.stderr)
    return 1 if undecided or len(refs) < args.refs * 0.9 else 0


if __name__ == "__main__":
    sys.exit(main())
