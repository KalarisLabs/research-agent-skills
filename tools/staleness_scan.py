"""Report stale content in skills: retired model IDs, end-of-life Python versions, and past "upcoming" dates.

Report only: this never edits a skill and always exits 0 on a completed scan (2 on a usage error). Use it to
plan fixes (adapted skills through third_party/patches/), not as a gate.

Checks
  retired-model     a model ID the provider has shut down (requests fail)
  deprecated-model  a model ID with an announced shutdown date that has not passed yet
  eol-python-pin    an exact Python version that is end-of-life (`python=3.9`, `python:3.8-slim`, `==3.7`)
  eol-python-min    an end-of-life minimum (`>=3.8`, `Python 3.9+`): still installs, but advertises old support
  past-upcoming     a date already in the past, in a sentence that talks about it as upcoming
                    (upcoming, deadline, will, due, scheduled, forthcoming, ...)

The model and Python tables below were checked against the sources in SOURCES on VERIFIED_ON. Re-check them
before relying on the report after REVIEW_BY; the scan prints a warning when that date has passed.

Usage:
    uv run tools/staleness_scan.py                                   # summary to stdout
    uv run tools/staleness_scan.py --json out.json --markdown out.md
    uv run tools/staleness_scan.py skills/foo --today 2026-12-18
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
MANIFEST = ROOT / "third_party" / "upstream-manifest.json"
TEXT_SUFFIXES = {".md", ".py", ".txt", ".toml", ".yaml", ".yml", ".json", ".cfg", ".sh", ".r", ".R", ".ipynb",
                 ".js", ".ts", ".ini", ".dockerfile"}
MAX_FILE_BYTES = 2 * 1024 * 1024

VERIFIED_ON = "2026-12-18"
REVIEW_BY = "2027-03-18"
SOURCES = {
    "anthropic": "https://platform.claude.com/docs/en/about-claude/model-deprecations",
    "openai": "https://platform.openai.com/docs/deprecations",
    "python": "https://devguide.python.org/versions/",
}

# (regex for the model ID, shutdown date, provider). IDs are matched case-sensitively and must not be part of a
# longer ID. Ambiguous short IDs (o1, o3, curie, davinci) only count in a model context (`model="o3"`,
# `engine: davinci`), so ontology CURIEs, ozone readings and "O(1)" do not match. The reported token is the
# `id` group when a pattern has one.
_B = r"(?<![\w.\-/])"   # left boundary
_E = r"(?![\w.\-])"     # right boundary (gpt-4 must not match gpt-4o or gpt-4.1)
_Q = r"""(?:model|engine|model_name)["']?\s*[=:]\s*["'`]?"""  # model context for ambiguous IDs
MODELS: list[tuple[str, str, str]] = [
    # Anthropic, Claude API retirement dates
    (r"claude-instant(?:-v?1(?:\.\d)?)?", "2024-11-06", "anthropic"),
    (r"claude-(?:v)?1(?:\.\d)?", "2024-11-06", "anthropic"),
    (r"claude-2(?:\.[01])?", "2025-07-21", "anthropic"),
    (r"claude-3-sonnet-20240229", "2025-07-21", "anthropic"),
    (r"claude-3-5-sonnet(?:-\d{8}|-latest)?", "2025-10-28", "anthropic"),
    (r"claude-3-opus(?:-\d{8}|-latest)?", "2026-01-05", "anthropic"),
    (r"claude-3-7-sonnet(?:-\d{8}|-latest)?", "2026-02-19", "anthropic"),
    (r"claude-3-5-haiku(?:-\d{8}|-latest)?", "2026-02-19", "anthropic"),
    (r"claude-3-haiku(?:-\d{8})?", "2026-04-20", "anthropic"),
    (r"claude-(?:sonnet-4|opus-4)-20250514", "2026-06-15", "anthropic"),
    (r"claude-opus-4-1(?:-\d{8})?", "2026-08-05", "anthropic"),
    (r"claude-sonnet-4-5(?:-\d{8})?", "2026-11-30", "anthropic"),
    (r"claude-opus-4-5(?:-\d{8})?", "2027-01-22", "anthropic"),
    # OpenAI, API shutdown dates
    (r"(?:text|code)-(?:ada|babbage|curie|davinci)-(?:edit-)?00[1-3]", "2024-01-04", "openai"),
    (r"code-cushman-00[12]", "2023-03-23", "openai"),
    (r"text-(?:similarity|search)-[a-z]+-(?:doc-|query-)?001", "2024-01-04", "openai"),
    (_Q + r"(?P<id>ada|babbage|curie|davinci)", "2024-01-04", "openai"),
    (r"gpt-3\.5-turbo(?:-\d{4})?(?:-16k(?:-\d{4})?)?(?:-instruct|-completions)?", "2026-10-23", "openai"),
    (r"(?:babbage|davinci)-002", "2026-09-28", "openai"),
    (r"gpt-4(?:-\d{4})?(?:-completions)?", "2026-10-23", "openai"),
    (r"gpt-4-32k(?:-\d{4})?", "2025-06-06", "openai"),
    (r"gpt-4-(?:1106-)?vision-preview", "2024-12-06", "openai"),
    (r"gpt-4-(?:1106|0125)-preview|gpt-4-turbo-preview", "2026-10-23", "openai"),
    (r"gpt-4-turbo(?:-\d{4}-\d{2}-\d{2})?", "2026-10-23", "openai"),
    (r"gpt-4\.5-preview", "2025-07-14", "openai"),
    (r"gpt-4\.1-nano(?:-\d{4}-\d{2}-\d{2})?", "2026-10-23", "openai"),
    (r"gpt-4o-2024-05-13", "2026-10-23", "openai"),
    (r"chatgpt-4o-latest", "2026-02-17", "openai"),
    (r"o1-preview|o1-mini", "2025-10-27", "openai"),
    (r"o1-pro(?:-\d{4}-\d{2}-\d{2})?|o1-2024-12-17", "2026-10-23", "openai"),
    (_Q + r"(?P<id>o1)", "2026-10-23", "openai"),
    (r"o3-mini(?:-\d{4}-\d{2}-\d{2})?", "2026-10-23", "openai"),
    (r"o4-mini(?:-\d{4}-\d{2}-\d{2})?", "2026-10-23", "openai"),
    (r"o3-pro(?:-\d{4}-\d{2}-\d{2})?|o3-2025-04-16", "2026-12-11", "openai"),
    (_Q + r"(?P<id>o3)", "2026-12-11", "openai"),
    (r"gpt-5(?:-mini|-nano|-pro)?(?:-\d{4}-\d{2}-\d{2})?", "2026-12-11", "openai"),
    (r"dall-e-[23]", "2026-05-12", "openai"),
    (r"gpt-4o(?:-mini)?(?:-\d{4}-\d{2}-\d{2})?", "2027-01-14", "openai"),
    (r"gpt-4\.1(?:-mini)?(?:-\d{4}-\d{2}-\d{2})?", "2027-01-14", "openai"),
    (r"tts-1(?:-hd)?", "2027-01-06", "openai"),
    (r"whisper-1", "2027-02-26", "openai"),
    (r"gpt-5\.1(?:-\d{4}-\d{2}-\d{2})?", "2027-04-01", "openai"),
]
_MODEL_RES = [(re.compile(_B + pat + _E), dt.date.fromisoformat(d), prov) for pat, d, prov in MODELS]

PYTHON_EOL = {7: "2023-06-27", 8: "2024-10-07", 9: "2025-10-31", 10: "2026-10-01"}
_PY_PIN_RES = [
    re.compile(r"\bpython\s*={1,2}\s*3\.(\d+)\b", re.I),                    # conda python=3.9, python==3.8
    re.compile(r"\bpython:3\.(\d+)(?:[-.\w]*)"),                              # docker python:3.9-slim
    re.compile(r"\bpython3\.(\d+)\b"),                                         # python3.8 executables / paths
    re.compile(r"(?:python-version|python_version)\s*[:=]\s*[\"']?3\.(\d+)\b", re.I),
]
_PY_MIN_RES = [
    re.compile(r"(?:requires-python|python_requires)\s*=\s*[\"']\s*>=?\s*3\.(\d+)", re.I),
    re.compile(r"\bpython\s*>=\s*3\.(\d+)", re.I),
    re.compile(r"\bPython\s+3\.(\d+)\s*(?:\+|or (?:later|higher|newer|above))", re.I),
    re.compile(r"\bPython\s*(?:version\s*)?(?:>=|≥)\s*3\.(\d+)", re.I),
]

MONTHS = ("january february march april may june july august september october november december").split()
_MON = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|" \
       r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
_DATE_RES = [
    (re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b"), "ymd"),
    (re.compile(rf"\b({_MON})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(20\d\d)\b"), "mdy"),
    (re.compile(rf"\b(\d{{1,2}})\s+({_MON})\.?,?\s+(20\d\d)\b"), "dmy"),
    (re.compile(rf"\b({_MON})\.?\s+(20\d\d)\b"), "my"),
]
_UPCOMING_RE = re.compile(r"\b(?:upcoming|forthcoming|will (?:be|open|close|take|start|end|launch|change|become)|"
                          r"coming soon|is scheduled|are scheduled|scheduled for|deadline|due (?:on|by)|"
                          r"submissions? (?:open|close)|planned for|expected (?:in|on|by))\b", re.I)
_NOT_UPCOMING_RE = re.compile(r"\bnot (?:yet )?upcoming\b|\bno longer\b", re.I)
# A date right after one of these is a review stamp or a start date, not an event described as upcoming.
_STAMP_RE = re.compile(r"(?:as of|reviewed on|reviewed|verified|checked|accessed|snapshot|updated|on or after|"
                       r"since|from|effective)\W{0,3}$", re.I)


def _month(name: str) -> int:
    """Month number from a full or abbreviated English name."""
    name = name.lower().rstrip(".")[:3]
    return [m[:3] for m in MONTHS].index(name) + 1


def find_dates(sentence: str) -> list[tuple[str, dt.date]]:
    """Return (text, date) pairs, skipping review stamps; month-year dates resolve to the month's last day."""
    out, taken = [], []
    for rx, kind in _DATE_RES:
        for m in rx.finditer(sentence):
            if any(a <= m.start() < b for a, b in taken):
                continue
            try:
                if kind == "ymd":
                    d = dt.date(int(m[1]), int(m[2]), int(m[3]))
                elif kind == "mdy":
                    d = dt.date(int(m[3]), _month(m[1]), int(m[2]))
                elif kind == "dmy":
                    d = dt.date(int(m[3]), _month(m[2]), int(m[1]))
                else:
                    y, mo = int(m[2]), _month(m[1])
                    d = (dt.date(y + (mo == 12), mo % 12 + 1, 1) - dt.timedelta(days=1))
            except ValueError:
                continue
            taken.append((m.start(), m.end()))
            if not _STAMP_RE.search(sentence[max(0, m.start() - 20):m.start()]):
                out.append((m.group(0), d))
    return out


def _sentences(line: str) -> list[str]:
    """Split a line into rough sentences."""
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", line) if s.strip()]


def scan_text(text: str, rel: str, today: dt.date) -> list[dict]:
    """Return findings for one file's text."""
    findings: list[dict] = []

    def add(kind: str, lineno: int, token: str, detail: str, line: str) -> None:
        findings.append({"file": rel, "line": lineno, "kind": kind, "token": token, "detail": detail,
                         "context": line.strip()[:200]})

    prose = rel.endswith(".md")
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
        if len(line) > 2000:
            line = line[:2000]
        seen_spans: list[tuple[int, int]] = []
        for rx, shut, prov in _MODEL_RES:
            for m in rx.finditer(line):
                if any(a <= m.start() < b for a, b in seen_spans):
                    continue
                seen_spans.append((m.start(), m.end()))
                token = m.group("id") if "id" in rx.groupindex else m.group(0)
                if shut <= today:
                    add("retired-model", lineno, token, f"{prov} shut this model down on {shut}", line)
                else:
                    add("deprecated-model", lineno, token, f"{prov} shuts this model down on {shut}", line)
        for kind, regexes in (("eol-python-pin", _PY_PIN_RES), ("eol-python-min", _PY_MIN_RES)):
            hit = False
            for rx in regexes:
                for m in rx.finditer(line):
                    minor = int(m.group(1))
                    eol = PYTHON_EOL.get(minor) if minor >= 7 else "2023-06-27"
                    if minor <= 10 and eol and dt.date.fromisoformat(eol) <= today:
                        add(kind, lineno, f"3.{minor}", f"Python 3.{minor} reached end of life on {eol}", line)
                        hit = True
                        break
                if hit:
                    break
        if not prose or in_fence:  # dates in code and examples are data, not claims about the future
            continue
        for sentence in _sentences(line):
            if not _UPCOMING_RE.search(sentence) or _NOT_UPCOMING_RE.search(sentence):
                continue
            for raw, d in find_dates(sentence):
                if d < today:
                    add("past-upcoming", lineno, raw, f"{d.isoformat()} is past but the sentence reads as upcoming",
                        sentence)
    return findings


def imported_skills() -> set[str]:
    """Names of skills imported from upstream (adapted)."""
    if not MANIFEST.exists():
        return set()
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {e["name"] for e in data.get("skills", []) if e.get("rewrite_status") == "imported"}


def iter_files(skill: Path):
    """Text files of one skill, skipping caches and oversized files."""
    for p in sorted(skill.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts:
            continue
        if p.suffix not in TEXT_SUFFIXES and p.name not in {"Dockerfile", "requirements.txt"}:
            continue
        if p.stat().st_size > MAX_FILE_BYTES:
            continue
        yield p


def scan(skills: list[Path], today: dt.date) -> list[dict]:
    """Scan skill folders; each finding carries the skill name and origin."""
    imported = imported_skills()
    out = []
    for skill in skills:
        for path in iter_files(skill):
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            rel = path.relative_to(skill.parent).as_posix()
            for f in scan_text(text, rel, today):
                f["skill"] = skill.name
                f["origin"] = "adapted" if skill.name in imported else "original"
                out.append(f)
    return out


def summarise(findings: list[dict], n_skills: int, today: dt.date) -> dict:
    """Counts by kind, by kind and origin, and skills affected per kind."""
    by_kind = Counter(f["kind"] for f in findings)
    skills_by_kind = {k: len({f["skill"] for f in findings if f["kind"] == k}) for k in by_kind}
    by_origin = Counter(f"{f['kind']}|{f['origin']}" for f in findings)
    tokens = Counter(f["token"] for f in findings if f["kind"] in ("retired-model", "deprecated-model"))
    return {"date": today.isoformat(), "skills_scanned": n_skills, "verified_on": VERIFIED_ON,
            "review_by": REVIEW_BY, "sources": SOURCES, "findings": len(findings),
            "skills_affected": len({f["skill"] for f in findings}),
            "by_kind": dict(sorted(by_kind.items())), "skills_by_kind": dict(sorted(skills_by_kind.items())),
            "by_kind_and_origin": dict(sorted(by_origin.items())), "model_ids": dict(tokens.most_common()),
            "python_by_version": dict(sorted(Counter(f"{f['kind']}|{f['token']}" for f in findings
                                                     if f["kind"].startswith("eol-python")).items()))}


def to_markdown(summary: dict, findings: list[dict]) -> str:
    """Human-readable report."""
    lines = ["# Staleness scan", "",
             f"Scanned {summary['skills_scanned']} skills on {summary['date']}. Model and Python tables verified "
             f"{summary['verified_on']} against: " + ", ".join(summary["sources"].values()) + ".", "",
             "Report only. Fix adapted skills through third_party/patches/.", "",
             "| Check | Findings | Skills | Original | Adapted |", "|---|---:|---:|---:|---:|"]
    for kind, n in summary["by_kind"].items():
        o = summary["by_kind_and_origin"].get(f"{kind}|original", 0)
        a = summary["by_kind_and_origin"].get(f"{kind}|adapted", 0)
        lines.append(f"| {kind} | {n} | {summary['skills_by_kind'][kind]} | {o} | {a} |")
    if summary["python_by_version"]:
        lines += ["", "## End-of-life Python by version", "", "| Check and version | Findings |", "|---|---:|"]
        lines += [f"| {k.replace('|', ' ')} | {n} |" for k, n in summary["python_by_version"].items()]
    if summary["model_ids"]:
        lines += ["", "## Model IDs found", "", "| Model ID | Occurrences |", "|---|---:|"]
        lines += [f"| `{t}` | {n} |" for t, n in summary["model_ids"].items()]
    lines += ["", "## Findings", "", "| Skill | Check | Token | Location | Detail |", "|---|---|---|---|---|"]
    for f in sorted(findings, key=lambda f: (f["kind"], f["skill"], f["file"], f["line"])):
        lines.append(f"| {f['skill']} | {f['kind']} | `{f['token']}` | `{f['file']}:{f['line']}` | "
                     f"{f['detail'].replace('|', '/')} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skills", nargs="*", type=Path, help="skill folders (default: all)")
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD)")
    ap.add_argument("--json", metavar="PATH", type=Path, help="write summary and findings as JSON")
    ap.add_argument("--markdown", metavar="PATH", type=Path, help="write a Markdown report")
    args = ap.parse_args(argv)
    try:
        today = dt.date.fromisoformat(args.today) if args.today else dt.datetime.now(dt.UTC).date()
    except ValueError:
        ap.error("--today must be YYYY-MM-DD")
    skills = args.skills or sorted(p for p in SKILLS_DIR.iterdir() if (p / "SKILL.md").is_file())
    missing = [s for s in skills if not s.is_dir()]
    if missing:
        ap.error(f"not a directory: {missing[0]}")
    if today > dt.date.fromisoformat(REVIEW_BY):
        print(f"warning: the model/Python tables were verified {VERIFIED_ON}; re-check {SOURCES} and update them",
              file=sys.stderr)
    findings = scan(skills, today)
    summary = summarise(findings, len(skills), today)
    print(json.dumps({k: summary[k] for k in ("findings", "skills_affected", "by_kind", "skills_by_kind",
                                              "by_kind_and_origin", "python_by_version")}, indent=2))
    if args.json:
        args.json.write_text(json.dumps({"summary": summary, "findings": findings}, indent=2) + "\n",
                             encoding="utf-8")
    if args.markdown:
        args.markdown.write_text(to_markdown(summary, findings), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
