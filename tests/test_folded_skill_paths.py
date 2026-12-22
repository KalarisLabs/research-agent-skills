"""Regression tests for skills folded into a host skill (wave-0 consolidation).

Folding moved scripts to ``skills/<host>/scripts/<old-name>/`` and assets to ``skills/<host>/assets/<old-name>/``.
These tests catch the bug class where a script still resolves ``parents[1] / "assets"`` or a document still tells
the reader to run a script from its pre-move location.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"

# Optional third-party packages a script may need; a failure for these is an environment gap, not a path bug.
OPTIONAL_IMPORT_MARKERS = ("liteparse", "markitdown", "exa_py", "exa-py", "geopandas", "pyogrio", "pyproj", "shapely", "requests")

NESTED_SCRIPTS = sorted(
    p
    for p in SKILLS.glob("*/scripts/*/*.py")
    if p.name not in {"_common.py", "__init__.py"} and "__pycache__" not in p.parts
)


@pytest.mark.parametrize("script", NESTED_SCRIPTS, ids=lambda p: p.relative_to(SKILLS).as_posix())
def test_nested_script_help_runs_from_its_folder(script: Path) -> None:
    """Every script in a scripts/<group>/ folder starts (imports its sibling ``_common`` etc.)."""
    proc = subprocess.run([sys.executable, str(script), "--help"], capture_output=True, text=True, timeout=60)
    if proc.returncode != 0 and any(m in proc.stderr + proc.stdout for m in OPTIONAL_IMPORT_MARKERS):
        pytest.skip("optional dependency not installed")
    assert proc.returncode == 0, proc.stderr[-800:]


def test_treatment_plan_generate_template_writes_every_template(tmp_path: Path) -> None:
    """clinical-reports/scripts/treatment-plans/generate_template.py finds assets/treatment-plans after the move."""
    scripts = SKILLS / "clinical-reports" / "scripts" / "treatment-plans"
    sys.path.insert(0, str(scripts))
    try:
        import _common  # type: ignore[import-not-found]
        import generate_template  # type: ignore[import-not-found]

        out = tmp_path / "package"
        report = generate_template.generate_package(
            str(out), subject_ref="SYNTHETIC-CASE-001", classification="synthetic"
        )
        expected = {output for _, output in _common.TEMPLATE_FILES.values()}
        assert {p.name for p in out.iterdir()} == expected
        assert report["counts"]["documents_generated"] == len(_common.TEMPLATE_FILES)
        for p in out.iterdir():
            json.loads(p.read_text(encoding="utf-8"))
    finally:
        sys.path.remove(str(scripts))
        sys.modules.pop("_common", None)
        sys.modules.pop("generate_template", None)


def test_treatment_plan_generate_template_cli(tmp_path: Path) -> None:
    script = SKILLS / "clinical-reports" / "scripts" / "treatment-plans" / "generate_template.py"
    out = tmp_path / "cli-package"
    proc = subprocess.run(
        [sys.executable, str(script), "--output-dir", str(out)], capture_output=True, text=True, timeout=60
    )
    assert proc.returncode == 0, proc.stderr[-800:]
    assert len(list(out.glob("*.json"))) == 6


# Paths in documents that name skills not shipped here (external skills or illustrative examples).
ALLOWED_MISSING_SKILL_REFS = {"pptx", "handle-numerical-data", "multi-topic-structure", "research-agent-skills"}
SKILL_PATH_RE = re.compile(r"(?<![\w./-])skills/([A-Za-z0-9_-]+)/([A-Za-z0-9_./-]*[A-Za-z0-9_])")


def _skill_docs() -> list[Path]:
    skip = {"unsloth"}
    return [p for p in SKILLS.rglob("*.md") if not (set(p.relative_to(SKILLS).parts) & skip)]


def test_documents_do_not_point_into_deleted_skill_folders() -> None:
    """``skills/<name>/...`` mentioned in a skill document must exist (folded skills moved into their host)."""
    missing = []
    for doc in _skill_docs():
        text = doc.read_text(encoding="utf-8")
        for m in SKILL_PATH_RE.finditer(text):
            name, rest = m.group(1), m.group(2)
            if name in ALLOWED_MISSING_SKILL_REFS or "<" in m.group(0) or "*" in m.group(0):
                continue
            if not (SKILLS / name / rest).exists():
                missing.append(f"{doc.relative_to(ROOT).as_posix()}: skills/{name}/{rest}")
    assert not missing, "stale skill paths:\n" + "\n".join(missing[:40])


COMMAND_RE = re.compile(r"python3?(?:\s+-\w+)*\s+((?:\./)?scripts/[A-Za-z0-9_./-]+\.py)")


def test_documented_script_commands_resolve_inside_their_skill() -> None:
    """A documented ``python scripts/x.py`` must not point at the pre-fold location.

    Docs may legitimately mention scripts of third-party repositories, so only flag the folding bug: ``x.py`` is
    missing at the documented path but exists in a ``scripts/<group>/`` subfolder of the same skill.
    """
    missing = []
    for skill in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        docs = [skill / "SKILL.md", *skill.glob("references/**/*.md")]
        for doc in docs:
            if not doc.is_file() or "unsloth" in doc.parts:
                continue
            for m in COMMAND_RE.finditer(doc.read_text(encoding="utf-8")):
                rel = m.group(1).removeprefix("./")
                if "<" in rel or (skill / rel).exists():
                    continue
                moved = list(skill.glob(f"scripts/*/{Path(rel).name}"))
                if moved:
                    missing.append(
                        f"{doc.relative_to(ROOT).as_posix()}: {rel} -> {moved[0].relative_to(skill).as_posix()}"
                    )
    assert not missing, "documented commands point at pre-fold script paths:\n" + "\n".join(missing[:40])


def test_event_study_template_has_cli_and_exit_codes(tmp_path):
    import subprocess
    import sys

    script = SKILLS_DIR / "causal-inference-panel" / "assets" / "event_study.py"
    helped = subprocess.run([sys.executable, str(script), "--help"], capture_output=True, text=True, encoding="utf-8")
    assert helped.returncode == 0 and "--out" in helped.stdout
    missing = subprocess.run([sys.executable, str(script), str(tmp_path / "none.csv")], capture_output=True, text=True,
                             encoding="utf-8")
    assert missing.returncode == 2


def test_did_template_assignments_are_not_swallowed_by_comments():
    r = (SKILLS_DIR / "causal-inference-panel" / "assets" / "did_template.R").read_text(encoding="utf-8")
    assert "\\n" not in r
    assert any(line.startswith("es <- aggte(") for line in r.splitlines())
