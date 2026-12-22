"""Score each skill against the skill standard v2 (static rubric, 0-100) and find overlapping skills.

This is the first of the three verification tiers (see benchmarks/README.md):
  1. static quality (this tool): deterministic, runs on every PR
  2. trigger routing (tools/trigger_bench.py): does the right skill get picked?
  3. task outcomes (benchmarks/task_evals): does the skill improve answers?

The rubric follows docs/maintainers/skill-standard.md. It scores the presence *and substance* of each
section, not single keywords (100 points):

  description   13  "Use when" triggers, "Not for"/"instead" routing, length + named entities, no marketing,
                    compatibility field
  metadata       6  metadata.last-reviewed (valid, not overdue), review-interval-days, status
  when_to_use    3  "When to use / when not" section that names a neighbour skill or a near miss
  intake         6  intake table (input | why | if missing) with ask / stop / default handling
  rules          8  MUST/NEVER rules (>= 3) plus a lookup rule ("not from memory") with a placeholder token
  verify_first   6  verify-first table naming a source per fact; references/facts.yaml with dated entries
  procedure     10  numbered steps that name exact commands, with expected output / decision table
  gate           8  verification gate: a command, pass/fail (exit 0) wording, and a bounded fix loop
  output         8  output contract: template, status values, provenance, a "Not checked" list
  stop           8  domain-specific stop/escalate rows (>= 3); the pasted generic block earns at most half
  example        7  worked example plus a case whose correct output is unverified / not found / cannot do
  traps          4  known traps, each dated when observed
  related        4  related skills that exist, each with a "switch when" condition
  scripts        5  docstring usage, argparse, exercised, exit codes documented (no scripts = full)
  length         4  <= 300 lines full credit, lighter credit to 500 (validate.py enforces the hard 500)
  penalty       -5  prose slop index > 30 (skills that quote slop as examples are exempt)

Boilerplate: the generic "## Agent operating procedure" block that tools/enrich.py appends to adapted skills is
detected. Every section part is scored twice, without and with that block, and the block can contribute at most
half of a part's points: part = max(score_without, 0.5 * score_with).

Rollout (ratchet): tools/quality_baseline.json records each existing skill's v2 score. `--check-baseline`
fails if a baselined skill's score drops below its recorded value, or if a skill that is not in the baseline
(a new skill) scores below the new-skill bar (80).

Usage:
    uv run tools/skill_quality.py                         # report for all skills
    uv run tools/skill_quality.py --check-baseline        # CI gate: ratchet + new-skill bar
    uv run tools/skill_quality.py my-skill --min-score 80 # gate one skill on an absolute bar
    uv run tools/skill_quality.py --write-baseline        # maintainers only: re-record every score
    uv run tools/skill_quality.py --ratchet               # raise baseline entries that improved
    uv run tools/skill_quality.py --json benchmarks/results/skill-quality.json \
        --markdown benchmarks/results/skill-quality.md
"""

from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import math
import re
import statistics
import sys
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, SKILLS_DIR, THIRD_PARTY, Skill, load_skills, load_yaml, write_text  # noqa: E402

sys.path.insert(0, str(ROOT / "tests"))
from script_inventory import help_testable  # noqa: E402

RUBRIC_VERSION = "v2"
NEW_SKILL_MIN = 80.0
BASELINE_PATH = ROOT / "tools" / "quality_baseline.json"
SOFT_LINES, HARD_LINES = 300, 500
DEFAULT_REVIEW_DAYS = 365
OVERDUE_POINTS = 1.0  # metadata credit a skill loses when its review goes overdue
BOILERPLATE_HEADING = "agent operating procedure"

MARKETING = re.compile(r"\b(comprehensive|powerful|advanced|cutting-edge|state-of-the-art|seamless(ly)?|robust|"
                       r"world-class|best-in-class|revolutionary|ultimate|next-generation)\b", re.I)
TRIGGER = re.compile(r"\b(use (it |this )?(when|for|to|if)|when (the user|you|a user)|trigger)", re.I)
NOT_FOR = re.compile(r"\b(not for|instead|do not use|don't use|rather than|use [`a-z0-9-]+ for)\b", re.I)
TIME_SENSITIVE = re.compile(r"\b(v\d+\.\d+|page limit|word limit|deadline|pricing|fee|endpoint|rate limit|"
                            r"model id|policy|==\d)", re.I)
SLOP_EXEMPT = {"unslop-academic-writing"}
TOKEN = re.compile(r"[a-z][a-z0-9+-]{2,}")
STOP = set("the and for with use when this that from into your are can will not you any all how what which its "
           "their them they has have been also such via using used uses more most other than then each per".split())

# Section title patterns (matched against ##/###/#### headings outside code fences).
SEC_WHEN = re.compile(r"when to use|when not|use this skill|when to apply|^scope\b|scope and", re.I)
SEC_INTAKE = re.compile(r"\bintake\b|\binputs?\b|required (inputs|evidence|information)|before you start|"
                        r"scope and required", re.I)
SEC_RULES = re.compile(r"\brules?\b|non-negotiable|guardrails|integrity|\bmust\b|\bnever\b", re.I)
SEC_VERIFY_FIRST = re.compile(r"verify first|verification contract|verified snapshot|source ledger|"
                              r"facts to (check|verify)|current policy|look ?up first", re.I)
SEC_PROCEDURE = re.compile(r"procedure|workflow|\bsteps?\b|quick ?start|\bprocess\b|how to run", re.I)
SEC_GATE = re.compile(r"verification gate|\bgate\b|verif|validat|quality check|\bchecks?\b|acceptance|"
                      r"lint and approve", re.I)
SEC_OUTPUT = re.compile(r"output|deliverable|report(ing)?\b|what to return|result format|response format", re.I)
SEC_STOP = re.compile(r"\bstop\b|escalat|when to ask|failure modes?|if this happens|hard cases|"
                      r"what can go wrong", re.I)
SEC_EXAMPLE = re.compile(r"worked example|\bexamples?\b|walkthrough|gold output|sample (output|report)", re.I)
SEC_TRAPS = re.compile(r"known traps|\btraps?\b|pitfalls|gotchas|mislead|common (issues|mistakes|errors|problems)|"
                       r"troubleshoot|quirks|caveats", re.I)
SEC_RELATED = re.compile(r"related|see also|next steps|hand ?offs?|neighbou?r", re.I)

IMPERATIVE = re.compile(r"\b(must|never|do not|don't|always|only|refuse|stop)\b", re.I)
LOOKUP_RULE = re.compile(r"from memory|never (guess|recall)|do not (guess|recall|state|quote|write|invent)|"
                         r"remembered|recalled|never (invent|fabricate|write) (a|an|any)", re.I)
PLACEHOLDER = re.compile(r"\[UNVERIFIED|UNVERIFIED|\[citation needed\]|status: missing|\bnot[- ]found\b|"
                         r"\[MISSING|\bunverified\b", re.I)
COMMAND = re.compile(r"`[^`\n]*(scripts/|python|uv run|pytest|Rscript|bash |npm |make |--[a-z])[^`\n]*`|"
                     r"^\s*(\$ )?(python3?|uv run|pytest|Rscript|bash|make|npx?) ", re.I | re.M)
EXPECT = re.compile(r"\b(expect|done when|until|exit(s| code)? ?0|output:|you should see|is done|prints|returns|"
                    r"succeeds when|passes when)\b", re.I)
PASS_FAIL = re.compile(r"\bexit(s|ing)?( code| status)? `?0`?|\bexit code|\bpass(es)?\b|\bfail(s|ed)?\b", re.I)
BOUND = re.compile(r"\b(at most|max(imum)?\.? \d|up to \d|(two|three|\d) (fix|attempts?|loops?|times|rounds)|"
                   r"twice|re-?run)\b", re.I)
STATUS_WORDS = ("verified", "unverified", "missing", "not-applicable", "not applicable", "not-found", "not found",
                "uncertain", "mismatch", "unresolved", "partial")
NOT_CHECKED = re.compile(r"not checked|not verified|what was not|unchecked|limitations|could not (check|verify)",
                         re.I)
PROVENANCE = re.compile(r"provenance|source( id| url)?:|\bsource\b|retrieved|access(ed)? date|locator", re.I)
NEGATIVE = re.compile(r"unverified|not found|not-found|cannot|can't|unidentifiable|negative control|no match|"
                      r"refus|abstain|insufficient|does not exist|missing", re.I)
DATED = re.compile(r"\b20\d\d-\d\d(-\d\d)?\b|\bobserved\b|\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* "
                   r"20\d\d\b", re.I)
SWITCH = re.compile(r"\b(when|if|for|instead|switch|use|after|before)\b", re.I)
EXIT_CODES = re.compile(r"exit codes?|exits? (with )?`?[012]`?|`0`[^\n]*`1`|exit `?[012]`?", re.I)
NUMBERED = re.compile(r"^\s*\d+[.)] ", re.M)
TABLE_ROW = re.compile(r"^\s*\|.*\|\s*$", re.M)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

BODY_PARTS = ("when_to_use", "intake", "rules", "verify_first", "procedure", "gate", "output", "stop", "example",
              "traps")
MAX_POINTS = {"description": 13, "metadata": 6, "when_to_use": 3, "intake": 6, "rules": 8, "verify_first": 6,
              "procedure": 10, "gate": 8, "output": 8, "stop": 8, "example": 7, "traps": 4, "related": 4,
              "scripts": 5, "length": 4}
assert sum(MAX_POINTS.values()) == 100


def _load_slop():
    """Load the slop checker from the unslop-academic-writing skill, if present."""
    path = SKILLS_DIR / "unslop-academic-writing" / "scripts" / "slop_check.py"
    if not path.exists():
        return None
    sys.dont_write_bytecode = True  # never leave __pycache__ inside skills/
    spec = importlib.util.spec_from_file_location("slop_check", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["slop_check"] = mod  # dataclasses resolve types through sys.modules
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


SLOP = _load_slop()


def tests_text() -> str:
    """Return the text of every test module (used to tell whether a script is exercised)."""
    return "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "tests").glob("*.py"))


@lru_cache(maxsize=1)
def skill_names() -> frozenset[str]:
    """Names of every skill folder in the repository."""
    return frozenset(p.name for p in SKILLS_DIR.iterdir() if (p / "SKILL.md").is_file()) if SKILLS_DIR.exists() \
        else frozenset()


@lru_cache(maxsize=1)
def boilerplate_rows() -> frozenset[str]:
    """First cells of the generic failure rows in third_party/operating-procedures.yaml, normalised."""
    try:
        proc = load_yaml(THIRD_PARTY / "operating-procedures.yaml")
    except OSError:
        return frozenset()
    rows = list(proc.get("common", {}).get("failures", []))
    for cat in proc.get("categories", {}).values():
        rows += cat.get("failures", []) or []
    return frozenset(_norm(r[0]) for r in rows if r)


def _norm(text: str) -> str:
    """Lowercase and collapse whitespace and punctuation for fuzzy row comparison."""
    return re.sub(r"[^a-z0-9]+", " ", str(text).lower()).strip()


# --------------------------------------------------------------------------- markdown parsing

@dataclass
class Section:
    """One markdown section: heading level, title and the text under it (including subsections)."""
    level: int
    title: str
    text: str


def strip_code(text: str) -> str:
    """Remove fenced code blocks (keeps inline code)."""
    return re.sub(r"^\s*(```|~~~).*?^\s*\1[^\n]*$", "", text, flags=re.S | re.M)


def parse_sections(body: str) -> list[Section]:
    """Split a markdown body into sections at ##, ### and #### headings that are outside code fences."""
    lines = body.splitlines()
    heads: list[tuple[int, int, str]] = []
    fence = None
    for i, line in enumerate(lines):
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            marker = stripped[:3]
            fence = None if fence == marker else (fence or marker)
            continue
        if fence:
            continue
        m = re.match(r"^(#{2,4})\s+(.+?)\s*#*\s*$", line)
        if m:
            heads.append((i, len(m.group(1)), m.group(2)))
    out = []
    for k, (i, level, title) in enumerate(heads):
        end = len(lines)
        for j, lvl, _ in heads[k + 1:]:
            if lvl <= level:
                end = j
                break
        out.append(Section(level, title, "\n".join(lines[i + 1:end])))
    return out


def remove_boilerplate(body: str) -> tuple[str, bool]:
    """Return (body without the generic 'Agent operating procedure' block, whether the block was present)."""
    lines = body.splitlines()
    start = next((i for i, ln in enumerate(lines) if re.match(r"^##\s+agent operating procedure\s*$", ln, re.I)),
                 None)
    if start is None:
        return body, False
    end = next((j for j in range(start + 1, len(lines)) if re.match(r"^#{1,2}\s", lines[j])), len(lines))
    return "\n".join(lines[:start] + lines[end:]), True


def find(sections: list[Section], pattern: re.Pattern, exclude: re.Pattern | None = None) -> list[Section]:
    """Sections whose title matches `pattern` (and not `exclude`)."""
    return [s for s in sections if pattern.search(s.title) and not (exclude and exclude.search(s.title))]


def joined(secs: list[Section]) -> str:
    """Concatenate the text of several sections."""
    return "\n".join(s.text for s in secs)


def table_rows(text: str) -> list[list[str]]:
    """Data rows of every markdown table in `text` (header and separator rows removed)."""
    rows: list[list[str]] = []
    block: list[str] = []
    for line in strip_code(text).splitlines() + [""]:
        if TABLE_ROW.match(line):
            block.append(line)
            continue
        if len(block) >= 2 and re.match(r"^\s*\|[\s:|-]+\|\s*$", block[1]):
            rows += [[c.strip() for c in r.strip().strip("|").split("|")] for r in block[2:]]
        block = []
    return rows


def table_headers(text: str) -> list[list[str]]:
    """Header rows of every markdown table in `text`."""
    lines = strip_code(text).splitlines()
    out = []
    for i in range(len(lines) - 1):
        if TABLE_ROW.match(lines[i]) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]) \
                and (i == 0 or not TABLE_ROW.match(lines[i - 1])):
            out.append([c.strip().lower() for c in lines[i].strip().strip("|").split("|")])
    return out


def list_items(text: str) -> list[str]:
    """Bullet, numbered and table-row items in `text`."""
    clean = strip_code(text)
    items = re.findall(r"^\s*(?:[-*+]|\d+[.)])\s+(.+)$", clean, re.M)
    return items + [" | ".join(r) for r in table_rows(clean)]


# --------------------------------------------------------------------------- body-section parts

def score_when(secs: list[Section], body: str) -> tuple[float, list[str]]:
    """When to use / when not (3): a section, plus a named neighbour skill or near miss."""
    found = find(secs, SEC_WHEN)
    if not found:
        return 0.0, ["no '## When to use / when not' section"]
    text = joined(found)
    names = set(re.findall(r"`([a-z0-9]+(?:-[a-z0-9]+)*)`", text)) & skill_names()
    routed = bool(names) or bool(re.search(r"\b(not for|when not|instead|do not use)\b", text, re.I))
    return 1.5 + (1.5 if routed else 0.0), [] if routed else ["'When to use' names no neighbour skill or near miss"]


def score_intake(secs: list[Section], body: str) -> tuple[float, list[str]]:
    """Intake (6): a section, an input table with >= 2 rows, and what to do when an input is missing."""
    found = find(secs, SEC_INTAKE)
    if not found:
        return 0.0, ["no '## Intake' table (input | why | if missing)"]
    text = joined(found)
    pts = 2.0
    rows = table_rows(text)
    pts += 2.0 if len(rows) >= 2 else (1.0 if rows or len(list_items(text)) >= 2 else 0.0)
    missing = re.search(r"\b(ask|stop|default|if missing|template|placeholder)\b", text, re.I)
    pts += 2.0 if missing else 0.0
    return pts, [] if missing else ["intake does not say what to do when an input is missing"]


def score_rules(secs: list[Section], body: str) -> tuple[float, list[str]]:
    """Rules (8): >= 3 MUST/NEVER lines in a rules section, plus a lookup rule with a placeholder token."""
    notes = []
    found = find(secs, SEC_RULES)
    text = joined(found)
    imperative = sum(bool(IMPERATIVE.search(i)) for i in list_items(text)) if found else 0
    pts = 4.0 if imperative >= 3 else (2.0 if imperative else 0.0)
    if imperative < 3:
        notes.append("fewer than 3 MUST/NEVER rules under a '## Rules' heading")
    clean = strip_code(body)
    lookup = [p for p in re.split(r"\n\s*\n|\n\s*[-*\d]", clean) if LOOKUP_RULE.search(p)]
    if lookup:
        pts += 2.0
        if any(re.search(r"`|scripts/|https?://|\bwith\b|\bvia\b|\bfrom (the|a)\b", p) for p in lookup):
            pts += 1.0
    else:
        notes.append("no lookup rule ('do not state X from memory; get it with <script/source>')")
    if PLACEHOLDER.search(clean):
        pts += 1.0
    else:
        notes.append("no placeholder for failed lookups ([UNVERIFIED: reason])")
    return pts, notes


def score_verify_first(secs: list[Section], body: str, skill_dir: Path) -> tuple[float, list[str]]:
    """Verify first (6): a fact table naming sources, and references/facts.yaml with dated entries."""
    found = find(secs, SEC_VERIFY_FIRST)
    facts = facts_yaml_ok(skill_dir)
    pts = 1.5 if facts else 0.0
    if not found:
        if not TIME_SENSITIVE.search(strip_code(body)) and not facts:
            return 2.0, ["no '## Verify first' table (nothing time-sensitive spotted, so partial credit)"]
        return pts, ["no '## Verify first' table (fact | where | how | facts.yaml key)"]
    rows = table_rows(joined(found))
    if len(rows) >= 2:
        pts += 3.0
        sourced = sum(bool(re.search(r"https?://|scripts/|facts\.yaml|`", " ".join(r))) for r in rows) / len(rows)
        pts += 1.5 * sourced
    else:
        pts += 1.5
    return min(pts, 6.0), [] if facts else ["no references/facts.yaml for time-sensitive facts"]


def facts_yaml_ok(skill_dir: Path) -> bool:
    """True when references/facts.yaml has at least one entry with key, value, source and a verified date."""
    path = skill_dir / "references" / "facts.yaml"
    if not path.is_file():
        return False
    try:
        data = load_yaml(path) or {}
    except Exception:  # noqa: BLE001 - any YAML error means no credit
        return False
    facts = data.get("facts") if isinstance(data, dict) else None
    return bool(facts) and all(isinstance(f, dict) and {"key", "value", "source", "verified"} <= set(f)
                               for f in facts)


def _steps(text: str) -> list[str]:
    """Numbered steps in `text`, each with the lines that follow it (code included) up to the next step."""
    lines, steps, cur = text.splitlines(), [], None
    for ln in lines:
        if NUMBERED.match(ln) or re.match(r"^#{2,4}\s+(step\s+)?\d+[.):]?\s", ln, re.I):
            if cur is not None:
                steps.append(cur)
            cur = ln
        elif cur is not None:
            cur += "\n" + ln
    if cur is not None:
        steps.append(cur)
    return steps


def score_procedure(secs: list[Section], body: str) -> tuple[float, list[str]]:
    """Procedure (10): numbered steps in a procedure section that name commands and say when they are done."""
    notes = []
    found = find(secs, SEC_PROCEDURE)
    text = joined(found)
    steps = _steps(text) if found else []
    if len(steps) >= 3:
        pts = 3.0
    else:
        steps = _steps(body)
        pts = 1.5 if len(steps) >= 3 else 0.0
        notes.append("no numbered '## Procedure' with 3+ steps")
    if steps:
        with_cmd = sum(bool(COMMAND.search(s) or re.search(r"`[^`\n]+`", s)) for s in steps) / len(steps)
        pts += 4.0 * with_cmd
        if with_cmd < 0.5:
            notes.append("most procedure steps name no exact command or path")
    scope = text if found else body
    pts += 1.5 if len(table_rows(scope)) >= 2 else 0.0
    pts += 1.5 if EXPECT.search(strip_code(scope)) else 0.0
    return pts, notes


def score_gate(secs: list[Section], body: str) -> tuple[float, list[str]]:
    """Verification gate (8): a section with a command, pass/fail (exit 0) wording and a bounded fix loop."""
    found = find(secs, SEC_GATE, exclude=SEC_VERIFY_FIRST)
    if not found:
        has = bool(COMMAND.search(body)) and bool(re.search(r"exit(s)?( code)? `?0`?", body, re.I))
        return (3.0, []) if has else (0.0, ["no '## Verification gate' with a command that must exit 0"])
    text = joined(found)
    pts = 2.0
    pts += 3.0 if COMMAND.search(text) else 0.0
    pts += 1.5 if PASS_FAIL.search(text) else 0.0
    pts += 1.5 if BOUND.search(text) else 0.0
    notes = [] if COMMAND.search(text) else ["verification gate names no command"]
    return pts, notes


def score_output(secs: list[Section], body: str) -> tuple[float, list[str]]:
    """Output contract (8): template, status values, provenance and a 'Not checked' list."""
    found = find(secs, SEC_OUTPUT)
    if not found:
        return 0.0, ["no '## Output contract' (template + status values + provenance)"]
    text = joined(found)
    pts = 2.0
    template = bool(re.search(r"```|~~~", text)) or len(table_rows(text)) >= 2
    pts += 2.0 if template else 0.0
    low = text.lower()
    statuses = {w.replace(" ", "-") for w in STATUS_WORDS if re.search(rf"\b{re.escape(w)}\b", low)}
    pts += 2.0 if len(statuses) >= 2 else (1.0 if statuses else 0.0)
    pts += 1.0 if PROVENANCE.search(text) else 0.0
    pts += 1.0 if NOT_CHECKED.search(text) else 0.0
    notes = [] if len(statuses) >= 2 else ["output contract lacks status values (verified | unverified | missing)"]
    return pts, notes


def score_stop(secs: list[Section], body: str, exclude_generic: bool = True) -> tuple[float, list[str]]:
    """Stop and escalate (8): >= 3 situation | action rows that are not the generic boilerplate rows.

    With `exclude_generic` (the native pass) rows copied from third_party/operating-procedures.yaml do not count;
    the with-boilerplate pass counts them, and score_skill halves that pass.
    """
    found = find(secs, SEC_STOP)
    rows = table_rows(joined(found)) if found else []
    for sec in secs:  # stop tables under other headings: header like "If this happens | Do this"
        for hdr in table_headers(sec.text):
            if len(hdr) >= 2 and re.search(r"\b(if|situation|when|problem|symptom)\b", hdr[0]) \
                    and re.search(r"\b(do|action|then|response|fix)\b", hdr[1]) and sec not in found:
                rows += table_rows(sec.text)
                break
    bullets = [i for i in list_items(joined(found)) if not i.count("|")] if found else []
    generic = boilerplate_rows() if exclude_generic else frozenset()
    domain = [r for r in rows if _norm(r[0]) not in generic] + bullets
    n = len(domain)
    pts = 8.0 * min(n, 3) / 3
    notes = [] if n >= 3 else [f"{n} domain-specific stop/escalate rows (need >= 3)"]
    return pts, notes


def score_example(secs: list[Section], body: str, skill_dir: Path) -> tuple[float, list[str]]:
    """Worked example (7): a substantial example, plus a case whose correct output is unverified / not found."""
    found = find(secs, SEC_EXAMPLE)
    text = joined(found)
    pts = 0.0
    if found and len([ln for ln in text.splitlines() if ln.strip()]) >= 5:
        pts = 4.0
    linked = [skill_dir / t for t in re.findall(r"\(?(references/[\w./-]*example[\w./-]*\.md)", body, re.I)]
    linked = [p for p in linked if p.is_file()]
    if not pts and linked:
        pts = 3.0
    if not pts:
        return 0.0, ["no '## Worked example' (input -> output)"]
    extra = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in linked)
    if NEGATIVE.search(text + "\n" + extra):
        pts += 3.0
        return pts, []
    return pts, ["worked example has no unverified / not-found / cannot-do case"]


def score_traps(secs: list[Section], body: str) -> tuple[float, list[str]]:
    """Known traps (4): >= 2 traps, dated when observed."""
    found = find(secs, SEC_TRAPS)
    if not found:
        return 0.0, ["no '## Known traps' section"]
    text = joined(found)
    n = len(list_items(text)) or len(re.findall(r"^\*\*", text, re.M))
    pts = 2.5 if n >= 2 else (1.5 if n == 1 or text.strip() else 0.0)
    if DATED.search(text):
        pts += 1.5
        return pts, []
    return pts, ["known traps carry no observed-on date"]


def score_related(secs: list[Section]) -> tuple[float, list[str]]:
    """Related skills (4): entries naming existing skills, each with a 'switch when' condition."""
    found = find(secs, SEC_RELATED)
    if not found:
        return 0.0, ["no '## Related skills' section"]
    items = list_items(joined(found))
    names = skill_names()
    valid = [i for i in items if set(re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)+|[a-z0-9]{3,}", i)) & names]
    pts = 1.0 + (1.5 if len(valid) >= 2 else 0.75 if valid else 0.0)
    if valid:
        def has_condition(item: str) -> bool:
            """A 'switch when' clause, or a table row whose second cell states the condition."""
            cells = [c.strip() for c in item.split(" | ")]
            return bool(SWITCH.search(re.sub(r"`[^`]*`", "", item))) or (len(cells) >= 2 and len(cells[1]) >= 10)
        with_when = sum(has_condition(i) for i in valid) / len(valid)
        pts += 1.5 * with_when
    return pts, [] if valid else ["related skills name no existing skill"]


# --------------------------------------------------------------------------- whole-skill parts

def score_description(meta: dict) -> tuple[float, list[str]]:
    """Description (13): triggers, near-miss routing, length + entities, no marketing, compatibility."""
    desc = " ".join(str(meta.get("description", "")).split())
    notes = []
    pts = 4.0 if TRIGGER.search(desc) else 0.0
    if not pts:
        notes.append("description lacks 'Use when ...' triggers")
    if NOT_FOR.search(desc):
        pts += 4.0
    else:
        notes.append("description has no 'Not for ...; use <skill> instead' routing")
    pts += 1.0 if 200 <= len(desc) <= 1024 else (0.5 if len(desc) >= 120 else 0.0)
    entities = set(re.findall(r"\b(?:[A-Z][A-Za-z0-9]*[A-Z0-9][A-Za-z0-9]*|[A-Z][a-z]+(?:[A-Z][a-z]+)+|"
                              r"\.[a-z]{2,5}\b|[A-Za-z]+\d+[A-Za-z\d]*)", desc))
    pts += 1.0 if len(entities) >= 3 else 0.0
    marketing = MARKETING.findall(desc)
    pts += 0.0 if marketing else 1.0
    if marketing:
        notes.append("marketing words in description")
    pts += 2.0 if meta.get("compatibility") else 0.0
    return pts, notes


def score_metadata(meta: dict, today: dt.date) -> tuple[float, list[str]]:
    """Metadata (6): last-reviewed (valid and not overdue), review-interval-days, status."""
    md = meta.get("metadata") if isinstance(meta.get("metadata"), dict) else {}
    notes, pts = [], 0.0
    interval = str(md.get("review-interval-days", "")).strip()
    days = int(interval) if interval.isdigit() and int(interval) > 0 else None
    if days:
        pts += 1.5
    else:
        notes.append("no metadata.review-interval-days")
    reviewed = str(md.get("last-reviewed", "")).strip()
    try:
        date = dt.date.fromisoformat(reviewed) if DATE_RE.match(reviewed) else None
    except ValueError:
        date = None
    if date and date <= today:
        pts += 2.0
        if (today - date).days <= (days or DEFAULT_REVIEW_DAYS):
            pts += OVERDUE_POINTS
        else:
            notes.append(f"review overdue (last-reviewed {reviewed})")
    else:
        notes.append("no valid metadata.last-reviewed")
    if str(md.get("status", "")).strip() in ("active", "deprecated"):
        pts += 1.5
    else:
        notes.append("no metadata.status (active | deprecated)")
    return pts, notes


def score_scripts(s: Skill, body: str, tests_blob: str) -> tuple[float, list[str]]:
    """Scripts (5): usage docstrings, argparse, exercised by tests/docs/--help, exit codes documented."""
    scripts = sorted((s.path / "scripts").glob("*.py")) if (s.path / "scripts").is_dir() else []
    scripts = [p for p in scripts if not p.name.startswith("_")]
    if not scripts:
        return 5.0, []
    texts = {p: p.read_text(encoding="utf-8", errors="replace") for p in scripts}
    doc = sum(bool(re.search(r'"""[\s\S]*?(usage|example)', t[:3000], re.I)) for t in texts.values()) / len(scripts)
    cli = sum("argparse" in t for t in texts.values()) / len(scripts)
    exercised = sum((p.name in tests_blob) or (p.name in body) or help_testable(p) for p in scripts) / len(scripts)
    pts = 1.0 * doc + 1.0 * cli + 1.5 * exercised
    notes = [] if exercised == 1 else ["some scripts are neither tested nor shown in SKILL.md"]
    if EXIT_CODES.search(body):
        pts += 1.5
    else:
        notes.append("SKILL.md does not document script exit codes (0 pass, 1 check failed, 2 bad input)")
    return round(pts, 2), notes


def score_length(s: Skill, body: str, lines: int) -> tuple[float, list[str]]:
    """Length (4): <= 300 lines full, lighter credit to 500; resolvable references/scripts links."""
    pts = 3.0 if lines <= SOFT_LINES else 2.0 if lines <= 400 else 1.0 if lines <= HARD_LINES else 0.0
    notes = [] if lines <= SOFT_LINES else [f"SKILL.md has {lines} lines (target <= {SOFT_LINES})"]
    broken = [t for t in re.findall(r"\]\(((?:references|scripts|assets|templates)/[^)#\s]+)", body)
              if not (s.path / t).exists()]
    if broken:
        notes.append(f"broken links: {', '.join(broken[:3])}")
    else:
        pts += 1.0
    return pts, notes


def _slop_penalty(s: Skill, body: str, notes: list[str]) -> tuple[float, float | None]:
    """Return (penalty, slop index) for the prose slop check, which skills quoting slop are exempt from."""
    if SLOP is None or s.name in SLOP_EXEMPT:
        return 0.0, None
    slop_index = SLOP.analyse(re.sub(r"```.*?```", "", body, flags=re.S))["slop_index"]
    if slop_index > 30:
        notes.append(f"prose slop index {slop_index} (run unslop-academic-writing/scripts/slop_check.py)")
        return 5, slop_index
    return 0.0, slop_index


def _body_parts(s: Skill, body: str, native: bool = True) -> tuple[dict[str, float], dict[str, list[str]]]:
    """Score the body-section parts of one body text (`native`: the generic block has been removed)."""
    secs = parse_sections(body)
    fns = {
        "when_to_use": lambda: score_when(secs, body),
        "intake": lambda: score_intake(secs, body),
        "rules": lambda: score_rules(secs, body),
        "verify_first": lambda: score_verify_first(secs, body, s.path),
        "procedure": lambda: score_procedure(secs, body),
        "gate": lambda: score_gate(secs, body),
        "output": lambda: score_output(secs, body),
        "stop": lambda: score_stop(secs, body, exclude_generic=native),
        "example": lambda: score_example(secs, body, s.path),
        "traps": lambda: score_traps(secs, body),
    }
    parts, notes = {}, {}
    for key, fn in fns.items():
        pts, nt = fn()
        parts[key] = round(min(pts, MAX_POINTS[key]), 2)
        notes[key] = nt
    return parts, notes


def score_skill(s: Skill, tests_blob: str, today: dt.date | None = None) -> dict:
    """Score one skill against the v2 rubric and return its parts, notes and total."""
    today = today or dt.date.today()
    body = s.body
    lines = (s.path / "SKILL.md").read_text(encoding="utf-8").count("\n") + 1
    native, has_boiler = remove_boilerplate(body)
    parts: dict[str, float] = {}
    notes: list[str] = []

    own_parts, own_notes = _body_parts(s, native)
    if has_boiler:
        full_parts, _ = _body_parts(s, body, native=False)
    else:
        full_parts = own_parts
    for key in BODY_PARTS:
        parts[key] = round(max(own_parts[key], 0.5 * full_parts[key]), 2)
        if parts[key] < MAX_POINTS[key]:
            notes += own_notes[key]

    for key, (pts, nt) in {
        "description": score_description(s.meta),
        "metadata": score_metadata(s.meta, today),
        "related": score_related(parse_sections(body)),
        "scripts": score_scripts(s, body, tests_blob),
        "length": score_length(s, body, lines),
    }.items():
        parts[key] = round(min(pts, MAX_POINTS[key]), 2)
        notes += nt

    penalty, slop_index = _slop_penalty(s, body, notes)
    total = round(sum(parts.values()) - penalty, 1)
    overdue = any(n.startswith("review overdue") for n in notes)
    return {"name": s.name, "category": s.category, "score": total, "rubric": RUBRIC_VERSION, "parts": parts,
            "boilerplate": has_boiler, "overdue": overdue, "penalty": penalty, "slop_index": slop_index, "lines": lines,
            "notes": notes}


# --------------------------------------------------------------------------- overlap

def _tfidf_vectors(skills: list[Skill]) -> dict[str, dict[str, float]]:
    """Build L2-normalised tf-idf vectors from each skill's description."""
    docs = {s.name: [t for t in TOKEN.findall(str(s.meta.get("description", "")).lower()) if t not in STOP]
            for s in skills}
    df = Counter(t for toks in docs.values() for t in set(toks))
    n = len(docs)
    vecs = {}
    for name, toks in docs.items():
        tf = Counter(toks)
        v = {t: (1 + math.log(c)) * math.log(n / df[t]) for t, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs[name] = {t: x / norm for t, x in v.items()}
    return vecs


def tfidf_overlap(skills: list[Skill], threshold: float) -> list[tuple[str, str, float]]:
    """Return skill pairs whose description cosine similarity is at least `threshold`, highest first."""
    vecs = _tfidf_vectors(skills)
    names = sorted(vecs)
    pairs = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            va, vb = vecs[a], vecs[b]
            sim = sum(x * vb.get(t, 0.0) for t, x in va.items())
            if sim >= threshold:
                pairs.append((a, b, round(sim, 3)))
    return sorted(pairs, key=lambda p: -p[2])


# --------------------------------------------------------------------------- baseline (ratchet)

def adapted_names() -> set[str]:
    """Skills imported from upstream (third_party/upstream-manifest.json)."""
    manifest = json.loads((THIRD_PARTY / "upstream-manifest.json").read_text(encoding="utf-8"))
    return {s["name"] for s in manifest["skills"] if s.get("rewrite_status") == "imported"}


def load_baseline(path: Path = BASELINE_PATH) -> dict[str, float]:
    """Recorded v2 score per existing skill ({} when the file is missing)."""
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {k: float(v) for k, v in data.get("skills", {}).items()}


def write_baseline(scores: dict[str, float], path: Path = BASELINE_PATH) -> None:
    """Write the ratchet baseline (sorted, one skill per line)."""
    data = {"rubric": RUBRIC_VERSION,
            "note": "Ratchet: CI fails if a listed skill scores below its value here. Skills not listed are new "
                    f"and must reach {NEW_SKILL_MIN:.0f}. Raise entries with --ratchet; never lower them by hand.",
            "skills": {k: scores[k] for k in sorted(scores)}}
    write_text(path, json.dumps(data, indent=1) + "\n")  # LF endings on every platform


def check_baseline(results: list[dict], baseline: dict[str, float], new_min: float) -> list[str]:
    """Return failure messages: baselined skills that dropped, new skills below `new_min`."""
    failures = []
    for r in results:
        if r["name"] in baseline:
            floor = baseline[r["name"]]
            # The calendar alone must not fail CI: add back the point a review going overdue costs.
            # validate.py warns about overdue reviews separately.
            comparable = r["score"] + (OVERDUE_POINTS if r.get("overdue") else 0.0)
            if comparable < floor - 0.05:
                failures.append(f"{r['name']}: score {r['score']} dropped below its baseline {floor}")
        elif r["score"] < new_min:
            failures.append(f"{r['name']}: new skill scores {r['score']} < {new_min} "
                            f"({'; '.join(r['notes'][:4])})")
    return failures


# --------------------------------------------------------------------------- reporting

def _select_skills(args: argparse.Namespace, skills: list[Skill]) -> list[Skill]:
    """Filter skills by name and by origin (original vs adapted from upstream)."""
    adapted = adapted_names()
    return [s for s in skills if (not args.skills or s.name in args.skills)
            and (args.origin == "all" or (s.name in adapted) == (args.origin == "adapted"))]


def _stats(scores: list[float]) -> str:
    """One-line summary statistics."""
    if not scores:
        return "n 0"
    return (f"n {len(scores):3d}  mean {statistics.mean(scores):5.1f}  median {statistics.median(scores):5.1f}  "
            f"min {min(scores):5.1f}  max {max(scores):5.1f}  >= {NEW_SKILL_MIN:.0f}: "
            f"{sum(x >= NEW_SKILL_MIN for x in scores)}")


def summary_groups(results: list[dict], adapted: set[str]) -> dict[str, list[float]]:
    """Scores split by origin and by whether the generic boilerplate block is present."""
    groups: dict[str, list[float]] = {"all": [], "original": [], "adapted": [], "with boilerplate": [],
                                      "without boilerplate": []}
    for r in results:
        groups["all"].append(r["score"])
        groups["adapted" if r["name"] in adapted else "original"].append(r["score"])
        groups["with boilerplate" if r["boilerplate"] else "without boilerplate"].append(r["score"])
    return groups


def histogram(scores: list[float], width: int = 10) -> list[str]:
    """Text histogram in `width`-point bins."""
    bins = Counter(min(int(x // width) * width, 100 - width) for x in scores)
    return [f"  {b:3d}-{b + width - 1:3d} {bins.get(b, 0):4d} {'#' * bins.get(b, 0)}"
            for b in range(0, 100, width) if bins.get(b, 0)]


def _print_report(args: argparse.Namespace, results: list[dict], overlaps: list[tuple[str, str, float]]) -> None:
    """Print the score table, split summaries and overlapping description pairs."""
    for r in results if args.skills else results[:25]:
        print(f"{r['score']:5.1f}  {r['name']:<42} {'; '.join(r['notes'][:2])}")
    if not results:
        return
    print(f"\nRubric {RUBRIC_VERSION}, {len(results)} skills")
    for label, scores in summary_groups(results, adapted_names()).items():
        if scores:
            print(f"  {label:<20} {_stats(scores)}")
    if not args.skills:
        print("\nDistribution:")
        print("\n".join(histogram([r["score"] for r in results])))
    if overlaps:
        print(f"\n{len(overlaps)} skill pairs with overlapping descriptions (cosine >= {args.overlap}):")
        for a, b, sim in overlaps[:15]:
            print(f"  {sim:.2f}  {a} <-> {b}")


def _write_outputs(args: argparse.Namespace, results: list[dict], overlaps: list[tuple[str, str, float]]) -> None:
    """Write the optional JSON and Markdown reports."""
    adapted = adapted_names()
    groups = {k: {"n": len(v), "mean": round(statistics.mean(v), 1) if v else None}
              for k, v in summary_groups(results, adapted).items()}
    report = {"rubric": RUBRIC_VERSION, "summary": groups, "skills": results,
              "overlaps": [{"a": a, "b": b, "similarity": s} for a, b, s in overlaps]}
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if args.markdown:
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        md = ["# Skill quality report", "",
              f"Generated by `tools/skill_quality.py` (rubric {RUBRIC_VERSION}, see "
              "docs/maintainers/skill-standard.md). Static rubric, 0-100.", "",
              "| Group | Skills | Mean |", "|---|---:|---:|"]
        md += [f"| {k} | {v['n']} | {v['mean']} |" for k, v in groups.items()]
        md += ["", "| Score | Skill | Origin | Boilerplate | Top issues |", "|---:|---|---|---|---|"]
        md += [f"| {r['score']} | `{r['name']}` | {'adapted' if r['name'] in adapted else 'original'} | "
               f"{'yes' if r['boilerplate'] else 'no'} | {'; '.join(r['notes'][:2]) or '-'} |"
               for r in sorted(results, key=lambda r: -r["score"])]
        args.markdown.write_text("\n".join(md) + "\n", encoding="utf-8")


def _build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skills", nargs="*", help="skill names (default: all)")
    ap.add_argument("--origin", choices=["all", "original", "adapted"], default="all")
    ap.add_argument("--min-score", type=float, help="exit 1 if any selected skill scores below this")
    ap.add_argument("--check-baseline", action="store_true",
                    help=f"exit 1 if a baselined skill dropped or a new skill scores < {NEW_SKILL_MIN:.0f}")
    ap.add_argument("--new-min", type=float, default=NEW_SKILL_MIN, help="bar for skills not in the baseline")
    ap.add_argument("--baseline", type=Path, default=BASELINE_PATH, help="ratchet baseline file")
    ap.add_argument("--write-baseline", action="store_true", help="re-record every selected skill's score")
    ap.add_argument("--ratchet", action="store_true", help="raise baseline entries that improved; drop deleted")
    ap.add_argument("--today", type=dt.date.fromisoformat, help="date used for review-overdue checks (YYYY-MM-DD)")
    ap.add_argument("--overlap", type=float, default=0.55, help="description-similarity threshold to report")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--markdown", type=Path)
    return ap


def _update_baseline(args: argparse.Namespace, results: list[dict]) -> None:
    """Apply --write-baseline / --ratchet."""
    current = {r["name"]: r["score"] for r in results}
    if args.write_baseline:
        write_baseline(current, args.baseline)
        print(f"wrote {len(current)} scores to {args.baseline}")
        return
    base = load_baseline(args.baseline)
    existing = skill_names()
    raised = {k: max(v, current.get(k, v)) for k, v in base.items() if k in existing}
    write_baseline(raised, args.baseline)
    print(f"ratcheted {sum(raised[k] > base[k] for k in raised)} entries, dropped {len(base) - len(raised)}")


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    args = _build_parser().parse_args(argv)
    skills = load_skills()
    selected = _select_skills(args, skills)
    blob = tests_text()
    today = args.today or dt.date.today()
    results = sorted((score_skill(s, blob, today) for s in selected), key=lambda r: r["score"])
    overlaps = tfidf_overlap(skills, args.overlap)

    _print_report(args, results, overlaps)
    _write_outputs(args, results, overlaps)
    if args.write_baseline or args.ratchet:
        _update_baseline(args, results)
    code = 0
    if args.check_baseline:
        failures = check_baseline(results, load_baseline(args.baseline), args.new_min)
        for f in failures:
            print(f"FAIL {f}")
        code = 1 if failures else code
    if args.min_score is not None:
        failing = [r for r in results if r["score"] < args.min_score]
        for r in failing:
            print(f"FAIL {r['name']}: {r['score']} < {args.min_score}: {'; '.join(r['notes'])}")
        code = 1 if failing else code
    return code


if __name__ == "__main__":
    sys.exit(main())
