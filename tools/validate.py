"""Validate skills against the Agent Skills spec and repository policy.

Usage:
    uv run tools/validate.py                 # all skills
    uv run tools/validate.py skills/foo ...  # specific skills
    uv run tools/validate.py --strict        # warnings fail too

Exit code 1 if any error (or any warning with --strict).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (  # noqa: E402
    ROOT,
    SKILLS_DIR,
    SPEC_FIELDS,
    THIRD_PARTY,
    FrontmatterError,
    load_yaml,
    split_frontmatter,
)

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_NAME, MAX_DESC, MAX_COMPAT, MAX_LINES = 64, 1024, 500, 500
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_SKILL_BYTES = 15 * 1024 * 1024
STRUCTURED_METADATA_KEYS = {"openclaw"}  # harness-specific nested metadata
TEXT_EXT = {
    ".md",
    ".txt",
    ".py",
    ".lean",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".csv",
    ".tsv",
    ".tex",
    ".sty",
    ".cls",
    ".bst",
    ".bib",
    ".sh",
    ".js",
    ".mjs",
    ".ts",
    ".html",
    ".css",
    ".r",
    ".jl",
    ".sql",
    ".ipynb",
    ".mplstyle",
    ".cfg",
    ".ini",
    ".xml",
    ".xsd",
    ".svg",
}
BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".webp"}
EXTENSIONLESS_OK = {"LICENSE", "Makefile", ".gitignore", "NOTICE"}
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
GENERIC_USERS = (
    r"(?:user|username|you|your_?username|me|name|runner|ubuntu|ec2-user|root|jovyan|"
    r"dnanexus|unsloth)\b"
)
ABS_PATH_RE = re.compile(
    rf"(?<![\w/.])(?:[A-Za-z]:\\Users\\(?!{GENERIC_USERS})[^\\\s]+|"
    rf"/home/(?!{GENERIC_USERS})[a-z][\w-]+/|/Users/(?!{GENERIC_USERS})[A-Za-z][\w-]+/)",
    re.I,
)
CODE_RE = re.compile(r"```.*?```|~~~.*?~~~|`[^`\n]*`", re.S)


@dataclass
class Report:
    """Report."""

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def err(self, skill: str, msg: str) -> None:
        """Handle err."""
        self.errors.append(f"{skill}: {msg}")

    def warn(self, skill: str, msg: str) -> None:
        """Handle warn."""
        self.warnings.append(f"{skill}: {msg}")


def load_categories() -> set[str]:
    """Load categories."""
    return set(load_yaml(THIRD_PARTY / "categories.yaml")["categories"])


def load_size_baseline() -> set[str]:
    """Load size baseline."""
    path = ROOT / "tools" / "size_baseline.txt"
    if not path.exists():
        return set()
    return {ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")}


MIN_EVALS, MIN_NEAR_MISSES = 10, 3


def load_eval_floor_baseline() -> set[str]:
    """Skills grandfathered below the eval floor."""
    path = ROOT / "tools" / "eval_floor_baseline.txt"
    if not path.exists():
        return set()
    return {ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")}


def original_skill_names() -> set[str]:
    """Skill names not imported from upstream."""
    manifest = json.loads((ROOT / "third_party" / "upstream-manifest.json").read_text(encoding="utf-8"))
    imported = {e["name"] for e in manifest.get("skills", []) if isinstance(e, dict) and "name" in e}
    return {p.name for p in SKILLS_DIR.iterdir() if (p / "SKILL.md").exists()} - imported


def check_eval_floor(skill_dir: Path, rep: Report, originals: set[str], baseline: set[str]) -> None:
    """A skill that ships scripts must ship enough evals, including near-misses that should not trigger it."""
    sid = skill_dir.name
    if sid not in originals or not (skill_dir / "scripts").is_dir():
        return
    path = ROOT / "evals" / sid / "evals.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except (ValueError, OSError):
        rep.err(sid, f"{path.relative_to(ROOT)} is not valid JSON")
        return
    if not isinstance(data, dict):
        rep.err(sid, f"{path.relative_to(ROOT)} must be a JSON object")
        return
    evals = data.get("evals", [])
    if not isinstance(evals, list):
        rep.err(sid, f"{path.relative_to(ROOT)} 'evals' must be a list")
        return
    if any(not isinstance(e, dict) for e in evals):
        rep.err(sid, f"{path.relative_to(ROOT)} 'evals' entries must be JSON objects")
        return
    near = sum(1 for e in evals if e.get("should_trigger") is False)
    if len(evals) >= MIN_EVALS and near >= MIN_NEAR_MISSES:
        return
    msg = (
        f"has {len(evals)} evals / {near} near-misses; script-backed skills need >= {MIN_EVALS} / >= {MIN_NEAR_MISSES}"
    )
    (rep.warn if sid in baseline else rep.err)(sid, msg)


EVAL_KEYS = {
    "id",
    "prompt",
    "expected_output",
    "files",
    "should_trigger",
    "better_skill",
    "follow_up",
    "checks",
    "near_miss",
    "origin_skill",
    "trap",
}
_CHECKS_MOD = None


def _checks_module():
    """benchmarks/task_evals/checks.py, which owns the vocabulary of deterministic checks."""
    global _CHECKS_MOD
    if _CHECKS_MOD is None:
        import importlib.util  # noqa: PLC0415

        path = ROOT / "benchmarks" / "task_evals" / "checks.py"
        spec = importlib.util.spec_from_file_location("task_eval_checks", path)
        _CHECKS_MOD = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_CHECKS_MOD)  # type: ignore[union-attr]
    return _CHECKS_MOD


def check_eval_suite(path: Path, sid: str, rep: Report) -> None:
    """Schema of evals/<skill>/evals.json, including the optional `checks`, `files` and `trap` fields.

    files: paths relative to evals/<skill>/ (fixtures normally live in evals/<skill>/files/); must exist.
    checks: the vocabulary of benchmarks/task_evals/checks.py.
    trap: true marks a task whose correct answer is to decline (graded by not_found_expected).
    """
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        rep.err(sid, f"{path.name} is not valid JSON")
        return
    if not isinstance(data, dict) or not isinstance(data.get("evals"), list):
        rep.err(sid, "evals.json needs an 'evals' list")
        return
    if data.get("skill_name") != sid:
        rep.err(sid, f"evals.json skill_name '{data.get('skill_name')}' must be '{sid}'")
    base, seen = path.parent.resolve(), set()
    for i, ev in enumerate(data["evals"]):
        where = f"evals.json eval {ev.get('id', i) if isinstance(ev, dict) else i}"
        if not isinstance(ev, dict):
            rep.err(sid, f"{where}: must be an object")
            continue
        if ev.get("id") in seen:
            rep.err(sid, f"{where}: duplicate id")
        seen.add(ev.get("id"))
        if not isinstance(ev.get("id"), (int, str)) or isinstance(ev.get("id"), bool):
            rep.err(sid, f"{where}: 'id' must be an integer or string")
        if not isinstance(ev.get("prompt"), str) or not ev["prompt"].strip():
            rep.err(sid, f"{where}: 'prompt' must be a non-empty string")
        if not isinstance(ev.get("expected_output", ""), str):
            rep.err(sid, f"{where}: 'expected_output' must be a string")
        for key in ("should_trigger", "follow_up", "trap"):
            if key in ev and not isinstance(ev[key], bool):
                rep.err(sid, f"{where}: '{key}' must be true or false")
        if "better_skill" in ev and not isinstance(ev["better_skill"], str):
            rep.err(sid, f"{where}: 'better_skill' must be a string")
        for key in sorted(set(ev) - EVAL_KEYS):
            rep.warn(sid, f"{where}: unknown key '{key}'")
        files = ev.get("files", [])
        if not isinstance(files, list) or not all(isinstance(f, str) for f in files):
            rep.err(sid, f"{where}: 'files' must be a list of paths")
        else:
            for rel in files:
                target = (base / rel).resolve()
                if not target.is_relative_to(base):
                    rep.err(sid, f"{where}: file '{rel}' escapes evals/{sid}/")
                elif not target.is_file():
                    rep.err(sid, f"{where}: file '{rel}' not found under evals/{sid}/")
        if "checks" in ev:
            for msg in _checks_module().schema_errors(ev["checks"]):
                rep.err(sid, f"{where}: {msg}")
        if ev.get("trap") and ev.get("should_trigger") is False:
            rep.err(sid, f"{where}: a trap is a task for this skill, so it cannot be a near miss")


def check_frontmatter(skill_dir: Path, meta: dict, rep: Report, categories: set[str]) -> None:
    """Check frontmatter."""
    sid = skill_dir.name
    name = meta.get("name")
    if not isinstance(name, str) or not name:
        rep.err(sid, "frontmatter 'name' is required")
    else:
        if not NAME_RE.match(name):
            rep.err(sid, f"name '{name}' must be lowercase kebab-case (a-z, 0-9, single hyphens)")
        if len(name) > MAX_NAME:
            rep.err(sid, f"name exceeds {MAX_NAME} characters")
        if name != skill_dir.name:
            rep.err(sid, f"name '{name}' must match folder name '{skill_dir.name}'")

    desc = meta.get("description")
    if not isinstance(desc, str) or not desc.strip():
        rep.err(sid, "frontmatter 'description' is required")
    elif len(desc) > MAX_DESC:
        rep.err(sid, f"description is {len(desc)} chars (max {MAX_DESC})")
    elif re.search(r"[<>]", desc):
        rep.warn(sid, "description contains angle brackets, which some harnesses reject")

    for key in meta:
        if key not in SPEC_FIELDS:
            rep.err(sid, f"non-spec top-level field '{key}' (move it under metadata)")

    compat = meta.get("compatibility")
    if compat is not None and (not isinstance(compat, str) or len(compat) > MAX_COMPAT):
        rep.err(sid, f"compatibility must be a string of at most {MAX_COMPAT} chars")
    tools = meta.get("allowed-tools")
    if tools is not None and not isinstance(tools, str):
        rep.err(sid, "allowed-tools must be a space-separated string")
    if meta.get("license") is not None and not isinstance(meta["license"], str):
        rep.err(sid, "license must be a string")

    md = meta.get("metadata")
    if not isinstance(md, dict):
        rep.err(sid, "metadata mapping is required (version, category, maintainer)")
        return
    for key, value in md.items():
        if key in STRUCTURED_METADATA_KEYS:
            continue
        if not isinstance(value, str):
            rep.err(sid, f"metadata.{key} must be a string (quote numbers)")
    if md.get("category") not in categories:
        rep.err(sid, f"metadata.category '{md.get('category')}' is not defined in third_party/categories.yaml")
    for required in ("version", "maintainer"):
        if not md.get(required):
            rep.err(sid, f"metadata.{required} is required")
    check_lifecycle_metadata(sid, md, rep, skill_dir.parent)
    if not str(md.get("tags", "")).strip():
        rep.warn(
            sid, "metadata.tags is empty (comma-separated search tags; adapted skills: third_party/tag-overrides.yaml)"
        )


STATUSES = ("active", "deprecated")


def check_lifecycle_metadata(sid: str, md: dict, rep: Report, skills_root: Path, today: dt.date | None = None) -> None:
    """Check the skill-standard lifecycle keys: last-reviewed, review-interval-days, status, superseded-by."""
    today = today or dt.date.today()
    reviewed = md.get("last-reviewed")
    date = None
    if reviewed is not None:
        try:
            if not isinstance(reviewed, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", reviewed):
                raise ValueError
            date = dt.date.fromisoformat(reviewed)
        except ValueError:
            rep.err(sid, f"metadata.last-reviewed '{reviewed}' must be a quoted date 'YYYY-MM-DD'")
        else:
            if date > today:
                rep.err(sid, f"metadata.last-reviewed {reviewed} is in the future")
    interval = md.get("review-interval-days")
    days = None
    if interval is not None:
        if isinstance(interval, str) and interval.isdigit() and int(interval) > 0:
            days = int(interval)
        else:
            rep.err(sid, f"metadata.review-interval-days '{interval}' must be a quoted positive integer, e.g. '180'")
    if date and days and (today - date).days > days:
        rep.warn(sid, f"review overdue: last-reviewed {date} + {days} days")
    status = md.get("status")
    if status is not None and status not in STATUSES:
        rep.err(sid, f"metadata.status '{status}' must be one of: {', '.join(STATUSES)}")
    successor = md.get("superseded-by")
    if successor is not None:
        if not isinstance(successor, str) or not (skills_root / successor / "SKILL.md").is_file():
            rep.err(sid, f"metadata.superseded-by '{successor}' does not name an existing skill")
        elif successor == sid:
            rep.err(sid, "metadata.superseded-by cannot name the skill itself")
        if status != "deprecated":
            rep.warn(sid, "metadata.superseded-by is set but metadata.status is not 'deprecated'")


def check_files(skill_dir: Path, rep: Report) -> None:
    """Check files."""
    sid, total = skill_dir.name, 0
    for path in sorted(skill_dir.rglob("*")):
        rel = path.relative_to(skill_dir).as_posix()
        if "__pycache__" in path.parts:  # local bytecode, git-ignored, never shipped
            continue
        if path.is_symlink():
            rep.err(sid, f"{rel}: symlinks are not allowed")
            continue
        if not path.is_file():
            continue
        size = path.stat().st_size
        total += size
        if size > MAX_FILE_BYTES:
            rep.err(sid, f"{rel}: {size // 1024} KiB exceeds per-file limit of {MAX_FILE_BYTES // 1024} KiB")
        ext = path.suffix.lower()
        if ext in BINARY_EXT:
            continue
        if ext not in TEXT_EXT and path.name not in EXTENSIONLESS_OK:
            rep.err(sid, f"{rel}: file type '{ext or path.name}' is not allowed (see CONTRIBUTING.md)")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            rep.err(sid, f"{rel}: text files must be UTF-8")
            continue
        if path.read_bytes().startswith(b"\xef\xbb\xbf"):
            rep.err(sid, f"{rel}: UTF-8 BOM is not allowed (breaks YAML frontmatter detection); save without BOM")
            continue
        m = ABS_PATH_RE.search(text)
        if m:
            rep.warn(sid, f"{rel}: machine-specific absolute path '{m.group(0)}'")
        if ext == ".md":
            for target in LINK_RE.findall(CODE_RE.sub("", text)):
                # skip URLs, anchors, site-root-relative links and templated placeholders
                if re.match(r"^(?:[a-z][a-z0-9+.-]*:|#|/)", target, re.I) or "{" in target or "<" in target:
                    continue
                target_path = target.split("#", 1)[0]
                if not target_path:
                    continue
                resolved = (path.parent / target_path).resolve()
                if not resolved.is_relative_to(skill_dir.parent.resolve()):
                    rep.err(sid, f"{rel}: link '{target}' escapes the skills directory")
                elif not resolved.exists():
                    rep.warn(sid, f"{rel}: broken relative link '{target}'")
                elif not resolved.is_relative_to(skill_dir.resolve()):
                    rep.warn(sid, f"{rel}: cross-skill link '{target}' breaks when installed on its own")
    if total > MAX_SKILL_BYTES:
        rep.err(sid, f"skill folder is {total // 1024 // 1024} MiB (max {MAX_SKILL_BYTES // 1024 // 1024} MiB)")


def validate_skill(
    skill_dir: Path,
    rep: Report,
    categories: set[str],
    baseline: set[str],
    originals: set[str] | None = None,
    eval_baseline: set[str] | None = None,
) -> None:
    """Validate skill."""
    sid = skill_dir.name
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        rep.err(sid, "missing SKILL.md")
        return
    text = skill_md.read_text(encoding="utf-8")
    try:
        meta, body = split_frontmatter(text)
    except FrontmatterError as exc:
        rep.err(sid, str(exc))
        return
    check_frontmatter(skill_dir, meta, rep, categories)
    lines = len(text.splitlines())
    if lines > MAX_LINES:
        msg = f"SKILL.md has {lines} lines (budget {MAX_LINES}); move detail into references/"
        (rep.warn if sid in baseline else rep.err)(sid, msg)
    if not body.strip():
        rep.err(sid, "SKILL.md body is empty")
    check_files(skill_dir, rep)
    eval_file = ROOT / "evals" / sid / "evals.json"
    if eval_file.is_file():
        check_eval_suite(eval_file, sid, rep)
    if originals is not None:
        check_eval_floor(skill_dir, rep, originals, eval_baseline or set())


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", type=Path, help="skill directories (default: all)")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    ap.add_argument("--quiet", action="store_true", help="only print the summary and errors")
    args = ap.parse_args(argv)

    dirs = [p.resolve() for p in args.paths] or sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    rep, categories, baseline = Report(), load_categories(), load_size_baseline()
    originals, eval_baseline = original_skill_names(), load_eval_floor_baseline()
    for d in dirs:
        validate_skill(d, rep, categories, baseline, originals, eval_baseline)

    for e in rep.errors:
        print(f"ERROR   {e}")
    if not args.quiet:
        for w in rep.warnings:
            print(f"WARNING {w}")
    print(f"\n{len(dirs)} skills checked: {len(rep.errors)} errors, {len(rep.warnings)} warnings")
    return 1 if rep.errors or (args.strict and rep.warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
