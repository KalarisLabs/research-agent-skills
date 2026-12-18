"""Check the time-sensitive facts skills keep in references/facts.yaml.

Skills must not state volatile facts (page limits, fees, deadlines, model IDs, API endpoints) as bare prose. They
record each one in `skills/<name>/references/facts.yaml` with the source it came from and the date it was checked:

    facts:
      - key: nih.r01.research_strategy_pages
        value: "12"
        source: https://grants.nih.gov/...
        quote: "exact sentence from the source"
        verified: 2026-12-18
        expires: 2027-06-18

Offline mode (default, runs in `make check` and CI) validates the schema and dates:
  error    malformed file or entry, duplicate key, non-https source, bad or future `verified`,
           `expires` not after `verified`, or `expires` already passed
  warning  `expires` within --warn-days (default 30)

`--fetch` mode (weekly workflow) also downloads each source and reports whether the quote still appears, after
normalising HTML, entities, whitespace, case and typographic quotes/dashes. Only hosts in
security/allowed-domains.txt are fetched unless --any-domain is given; skipped hosts are reported, not hidden.
A quote that is gone is an error; a fetch that fails (timeout, HTTP error, PDF) is a warning.

Usage:
    uv run tools/check_volatile_facts.py                       # all skills, offline
    uv run tools/check_volatile_facts.py skills/foo            # one skill
    uv run tools/check_volatile_facts.py --fetch --markdown stale-facts.md --json stale-facts.json
    uv run tools/check_volatile_facts.py --today 2027-01-01    # pretend it is another day (tests, planning)

Exit codes: 0 no errors (and no warnings with --fail-on-warn), 1 errors found, 2 usage error.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
ALLOWED_DOMAINS = ROOT / "security" / "allowed-domains.txt"
FIELDS = ("key", "value", "source", "quote", "verified", "expires")
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9_.-]*$")
USER_AGENT = "research-agent-skills-freshness/1.0 (+https://github.com/KalarisLabs/research-agent-skills)"
MAX_BYTES = 5 * 1024 * 1024
TIMEOUT = 20
_TRANSLATE = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-",
                            "\u2014": "-", "\u00a0": " ", "\u2009": " ", "\u202f": " "})

for _stream in (sys.stdout, sys.stderr):  # Windows consoles default to cp1252
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")


def discover(paths: list[Path]) -> list[Path]:
    """Return facts.yaml files under the given skill folders (default: every skill)."""
    if not paths:
        return sorted(SKILLS_DIR.glob("*/references/facts.yaml"))
    out = []
    for p in paths:
        if p.is_file():
            out.append(p)
        elif (p / "references" / "facts.yaml").is_file():
            out.append(p / "references" / "facts.yaml")
    return sorted(out)


def _as_date(value: object) -> dt.date | None:
    """Accept YAML dates and 'YYYY-MM-DD' strings; anything else is None."""
    if isinstance(value, dt.datetime):
        return None
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value.strip()):
        try:
            return dt.date.fromisoformat(value.strip())
        except ValueError:
            return None
    return None


def _label(path: Path) -> str:
    """Path relative to the repository when possible."""
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def check_file(path: Path, today: dt.date, warn_days: int) -> tuple[list[dict], list[dict]]:
    """Validate one facts.yaml. Return (problems, facts) where facts are the well-formed entries."""
    problems: list[dict] = []
    facts: list[dict] = []
    where = _label(path)

    def add(level: str, kind: str, key: str, detail: str) -> None:
        problems.append({"file": where, "key": key, "level": level, "kind": kind, "detail": detail})

    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        add("error", "malformed", "-", f"cannot parse YAML: {exc}")
        return problems, facts
    if not isinstance(data, dict) or not isinstance(data.get("facts"), list):
        add("error", "malformed", "-", "top level must be a mapping with a `facts:` list")
        return problems, facts
    seen: set[str] = set()
    for i, entry in enumerate(data["facts"]):
        if not isinstance(entry, dict):
            add("error", "malformed", f"#{i}", "each fact must be a mapping")
            continue
        key = str(entry.get("key", f"#{i}"))
        missing = [f for f in FIELDS if entry.get(f) in (None, "")]
        if missing:
            add("error", "malformed", key, f"missing field(s): {', '.join(missing)}")
            continue
        bad = False
        if not KEY_RE.match(key):
            add("error", "malformed", key, "key must be lowercase dotted words, e.g. nih.r01.page_limit")
            bad = True
        if key in seen:
            add("error", "malformed", key, "duplicate key in this file")
            bad = True
        seen.add(key)
        if isinstance(entry["value"], (dict, list)):
            add("error", "malformed", key, "value must be a scalar (quote it as a string)")
            bad = True
        src = urlparse(str(entry["source"]))
        if src.scheme != "https" or not src.hostname:
            add("error", "malformed", key, f"source must be an https URL, got {entry['source']!r}")
            bad = True
        if not isinstance(entry["quote"], str) or len(entry["quote"].strip()) < 8:
            add("error", "malformed", key, "quote must be the exact source text (at least 8 characters)")
            bad = True
        verified, expires = _as_date(entry["verified"]), _as_date(entry["expires"])
        if verified is None:
            add("error", "malformed", key, f"verified must be a YYYY-MM-DD date, got {entry['verified']!r}")
            bad = True
        elif verified > today:
            add("error", "malformed", key, f"verified date {verified} is in the future")
            bad = True
        if expires is None:
            add("error", "malformed", key, f"expires must be a YYYY-MM-DD date, got {entry['expires']!r}")
            bad = True
        elif verified is not None and expires <= verified:
            add("error", "malformed", key, f"expires {expires} must be after verified {verified}")
            bad = True
        if bad:
            continue
        if expires < today:
            add("error", "expired", key, f"expired {expires} ({(today - expires).days} days ago); "
                                         f"re-check {entry['source']} and update verified/expires")
        elif (expires - today).days <= warn_days:
            add("warning", "expiring", key, f"expires {expires} (in {(expires - today).days} days)")
        facts.append({"file": where, **{f: entry[f] for f in FIELDS}})
    return problems, facts


def load_allowed_domains(path: Path = ALLOWED_DOMAINS) -> list[str]:
    """Domains from the allowlist (suffix match, comments ignored)."""
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip().lower()
        if line:
            out.append(line)
    return out


def host_allowed(host: str, allowed: list[str]) -> bool:
    """True when host equals or is a subdomain of an allowed domain."""
    host = host.lower().rstrip(".")
    return any(host == d or host.endswith("." + d) for d in allowed)


def normalise(text: str) -> str:
    """Comparable text: tags dropped, entities decoded, typographic marks folded, whitespace collapsed."""
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = html.unescape(text).translate(_TRANSLATE)
    return re.sub(r"\s+", " ", text).strip().casefold()


def http_get(url: str) -> tuple[str, str]:
    """Return (content type, decoded body) or raise OSError/urllib errors."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,text/plain,*/*"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:  # noqa: S310 - https enforced by check_file
        ctype = resp.headers.get("Content-Type", "")
        raw = resp.read(MAX_BYTES)
        charset = resp.headers.get_content_charset() or "utf-8"
    return ctype, raw.decode(charset, errors="replace")


def fetch_facts(facts: list[dict], allowed: list[str] | None,
                getter: Callable[[str], tuple[str, str]] = http_get) -> tuple[list[dict], list[dict]]:
    """Fetch each source once and check its quotes. `allowed=None` fetches any host.

    Returns (problems, results); every fact gets a result with status ok | quote-missing | fetch-failed |
    unsupported-content | skipped-domain.
    """
    problems: list[dict] = []
    results: list[dict] = []
    cache: dict[str, tuple[str, str] | Exception] = {}
    for f in facts:
        url = str(f["source"])
        host = urlparse(url).hostname or ""
        base = {"file": f["file"], "key": f["key"], "source": url}
        if allowed is not None and not host_allowed(host, allowed):
            results.append({**base, "status": "skipped-domain"})
            problems.append({**base, "level": "warning", "kind": "skipped-domain",
                             "detail": f"{host} is not in security/allowed-domains.txt; not fetched "
                                       "(add it after review, or run with --any-domain)"})
            continue
        if url not in cache:
            try:
                cache[url] = getter(url)
            except (OSError, ValueError, urllib.error.URLError) as exc:
                cache[url] = exc
        got = cache[url]
        if isinstance(got, Exception):
            results.append({**base, "status": "fetch-failed"})
            problems.append({**base, "level": "warning", "kind": "fetch-failed", "detail": f"could not fetch: {got}"})
            continue
        ctype, body = got
        if "pdf" in ctype.lower() or body.startswith("%PDF"):
            results.append({**base, "status": "unsupported-content"})
            problems.append({**base, "level": "warning", "kind": "unsupported-content",
                             "detail": "source is a PDF; check the quote by hand"})
            continue
        if normalise(str(f["quote"])) in normalise(body):
            results.append({**base, "status": "ok"})
        else:
            results.append({**base, "status": "quote-missing"})
            problems.append({**base, "level": "error", "kind": "quote-missing",
                             "detail": "the quoted text no longer appears at the source; the fact may have changed"})
    return problems, results


def to_markdown(problems: list[dict], n_files: int, n_facts: int, today: dt.date, fetched: bool) -> str:
    """Issue-ready report."""
    errors = [p for p in problems if p["level"] == "error"]
    warnings = [p for p in problems if p["level"] == "warning"]
    lines = ["# Volatile facts report", "",
             f"Checked {n_facts} fact(s) in {n_files} facts.yaml file(s) on {today.isoformat()}"
             + (" (sources fetched)." if fetched else " (offline: schema and dates only)."), "",
             f"**{len(errors)} error(s), {len(warnings)} warning(s).**", ""]
    if not problems:
        lines.append("Everything is current.")
        return "\n".join(lines) + "\n"
    lines += ["| Level | Skill file | Key | Problem | Detail |", "|---|---|---|---|---|"]
    for p in sorted(problems, key=lambda p: (p["level"] != "error", p["file"], p["key"])):
        detail = str(p["detail"]).replace("|", "\\|")
        lines.append(f"| {p['level']} | `{p['file']}` | `{p['key']}` | {p['kind']} | {detail} |")
    lines += ["", "To fix: open the source, confirm the value, update `value`, `quote`, `verified` and `expires` "
              "in the skill's references/facts.yaml (imported skills: via third_party/patches/), and update any "
              "SKILL.md text that depends on it."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", type=Path, help="skill folders or facts.yaml files (default: all skills)")
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD)")
    ap.add_argument("--warn-days", type=int, default=30, help="warn when a fact expires within N days (default 30)")
    ap.add_argument("--fetch", action="store_true", help="fetch each source and check the quote is still there")
    ap.add_argument("--any-domain", action="store_true", help="with --fetch, also fetch hosts not in the allowlist")
    ap.add_argument("--fail-on-warn", action="store_true", help="exit 1 on warnings too")
    ap.add_argument("--json", metavar="PATH", type=Path, help="write the findings as JSON")
    ap.add_argument("--markdown", metavar="PATH", type=Path, help="write an issue-ready Markdown report")
    args = ap.parse_args(argv)
    if args.today:
        today = _as_date(args.today)
        if today is None:
            ap.error("--today must be YYYY-MM-DD")
    else:
        today = dt.datetime.now(dt.UTC).date()
    if args.warn_days < 0:
        ap.error("--warn-days must be >= 0")

    files = discover(args.paths)
    problems: list[dict] = []
    facts: list[dict] = []
    for path in files:
        p, f = check_file(path, today, args.warn_days)
        problems += p
        facts += f
    results: list[dict] = []
    if args.fetch:
        p, results = fetch_facts(facts, None if args.any_domain else load_allowed_domains())
        problems += p

    for p in problems:
        print(f"{p['level']}: {p['file']}: {p['key']}: {p['kind']}: {p['detail']}")
    errors = sum(p["level"] == "error" for p in problems)
    warnings = len(problems) - errors
    print(f"{len(files)} facts file(s), {len(facts)} valid fact(s): {errors} error(s), {warnings} warning(s)")
    if args.json:
        args.json.write_text(json.dumps({"date": today.isoformat(), "files": len(files), "facts": len(facts),
                                         "problems": problems, "fetch_results": results}, indent=2) + "\n",
                             encoding="utf-8")
    if args.markdown:
        args.markdown.write_text(to_markdown(problems, len(files), len(facts), today, args.fetch), encoding="utf-8")
    return 1 if errors or (args.fail_on_warn and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
