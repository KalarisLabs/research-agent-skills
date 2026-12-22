"""third_party/aliases.yaml stays consistent with skills/, the import config and the provenance manifest."""

from __future__ import annotations

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
TP = ROOT / "third_party"
ALIASES = yaml.safe_load((TP / "aliases.yaml").read_text(encoding="utf-8"))
MANIFEST = json.loads((TP / "upstream-manifest.json").read_text(encoding="utf-8"))
SOURCES = yaml.safe_load((TP / "sources.yaml").read_text(encoding="utf-8"))["sources"]


def _on_disk(name: str) -> bool:
    return (ROOT / "skills" / name / "SKILL.md").is_file()


def test_renamed_targets_exist_and_old_names_are_gone():
    for old, new in (ALIASES.get("aliases") or {}).items():
        assert not _on_disk(old), f"{old} still exists but is aliased to {new}"
        assert _on_disk(new), f"alias target {new} (for {old}) does not exist"


def test_deprecated_names_are_gone_and_have_a_reason():
    for old, reason in (ALIASES.get("deprecated") or {}).items():
        assert not _on_disk(old), f"deprecated skill {old} still exists"
        assert isinstance(reason, str) and reason.strip(), f"deprecated skill {old} needs a reason"


def test_merged_manifest_entries_match_aliases_and_import_config():
    renamed = ALIASES.get("aliases") or {}
    merges = {name: host for s in SOURCES for name, host in (s.get("merges") or {}).items()}
    merged = {s["name"]: s["merged_into"] for s in MANIFEST["skills"] if s["rewrite_status"] == "merged"}
    assert merged == merges
    for name, host in merged.items():
        assert renamed.get(name) == host, f"aliases.yaml must map {name} -> {host}"


def test_deprecated_upstream_skills_are_excluded_from_imports():
    excluded = {k for s in SOURCES for k in (s.get("exclude") or {})}
    imported = {s["name"] for s in MANIFEST["skills"]}
    for old in ALIASES.get("deprecated") or {}:
        assert old not in imported, f"{old} is still in the manifest"
        if old in excluded:
            continue
        assert any(k.endswith("/" + old) or k == old for k in excluded), f"{old} must be excluded in sources.yaml"
