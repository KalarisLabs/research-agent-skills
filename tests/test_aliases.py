"""Deprecation and alias support in the catalog build and the Python installer."""

from __future__ import annotations

import json

import build_catalog
import pytest
from common import ROOT, Skill, load_yaml

from research_agent_skills.catalog import Catalog


def _skill(name: str, **md) -> Skill:
    meta = {"name": name, "description": "d", "metadata": {"category": "x", **md}}
    return Skill(path=ROOT / "skills" / name, meta=meta, body="")


def _aliases_file(tmp_path, text: str):
    p = tmp_path / "aliases.yaml"
    p.write_text(text, encoding="utf-8")
    return p


def test_repo_alias_file_is_valid():
    skills = build_catalog.load_skills()
    build_catalog.load_aliases(skills)  # raises on a bad entry
    assert isinstance(load_yaml(ROOT / "third_party" / "aliases.yaml")["aliases"], dict)


def test_alias_to_live_skill_ok(tmp_path):
    skills = [_skill("new")]
    p = _aliases_file(tmp_path, "aliases:\n  old: new\n")
    assert build_catalog.load_aliases(skills, p) == {"old": "new"}


@pytest.mark.parametrize(
    "text,msg",
    [
        ("aliases:\n  old: missing\n", "unknown skill"),
        ("aliases:\n  new: new\n", "still a skill"),
    ],
)
def test_bad_alias_rejected(tmp_path, text, msg):
    with pytest.raises(ValueError, match=msg):
        build_catalog.load_aliases([_skill("new")], _aliases_file(tmp_path, text))


def test_alias_to_deprecated_rejected(tmp_path):
    skills = [_skill("a", status="deprecated", **{"superseded-by": "b"}), _skill("b")]
    with pytest.raises(ValueError, match="deprecated"):
        build_catalog.load_aliases(skills, _aliases_file(tmp_path, "aliases:\n  old: a\n"))


def test_lifecycle_fields():
    a = _skill("a", status="deprecated", **{"superseded-by": "b"})
    b = _skill("b")
    known = {"a": a, "b": b}
    assert build_catalog.lifecycle(a, known) == {"status": "deprecated", "superseded_by": "b"}
    assert build_catalog.lifecycle(b, known) == {}


@pytest.mark.parametrize(
    "md",
    [
        {"status": "retired"},
        {"superseded-by": "b"},  # target without deprecated status
        {"status": "deprecated", "superseded-by": "nope"},  # unknown target
        {"status": "deprecated", "superseded-by": "a"},  # points at itself (deprecated)
    ],
)
def test_lifecycle_rejects_bad_metadata(md):
    a, b = _skill("a", **md), _skill("b")
    with pytest.raises(ValueError):
        build_catalog.lifecycle(a, {"a": a, "b": b})


def test_index_carries_status_and_aliases(monkeypatch):
    monkeypatch.setattr(build_catalog, "bundle_definitions", lambda skills: {})
    a = _skill("a", status="deprecated", **{"superseded-by": "b"})
    b = _skill("b")
    cats = {"categories": {"x": "desc"}}
    idx = build_catalog.build_index([a, b], cats, {}, {"old": "b"})
    by = {e["name"]: e for e in idx["skills"]}
    assert by["a"]["status"] == "deprecated" and by["a"]["superseded_by"] == "b"
    assert "status" not in by["b"]
    assert idx["aliases"] == {"old": "b"}
    assert "aliases" not in build_catalog.build_index([b], cats, {}, {})


def _catalog() -> Catalog:
    sk = lambda n, **kw: {"name": n, "category": "x", **kw}  # noqa: E731
    return Catalog(
        {
            "categories": [{"id": "x", "count": 3}],
            "aliases": {"gone": "new"},
            "skills": [sk("new"), sk("old", status="deprecated", superseded_by="new"), sk("other")],
        }
    )


def test_install_resolves_alias_and_deprecated():
    c = _catalog()
    assert [s.name for s in c.select(names=["gone"])] == ["new"]
    assert [s.name for s in c.select(names=["old"])] == ["new"]
    assert len(c.notices) == 2 and "'gone'" in c.notices[0]


def test_bulk_install_and_search_skip_deprecated():
    c = _catalog()
    assert [s.name for s in c.select(all_skills=True)] == ["new", "other"]
    assert [s.name for s in c.select(categories=["x"])] == ["new", "other"]
    assert [s.name for s in c.search("old")] == []


def test_removed_name_explains_why_it_was_removed():
    c = Catalog({"categories": [], "removed": {"vaex": "covered by polars"}, "skills": [{"name": "polars", "category": "x"}]})
    with pytest.raises(ValueError, match="'vaex' was removed: covered by polars"):
        c.select(names=["vaex"])


def test_index_publishes_removed_reasons(monkeypatch):
    monkeypatch.setattr(build_catalog, "bundle_definitions", lambda skills: {})
    b = _skill("b")
    cats = {"categories": {"x": "desc"}}
    idx = build_catalog.build_index([b], cats, {}, None, {"vaex": "covered by polars"})
    assert idx["removed"] == {"vaex": "covered by polars"}
    assert "removed" not in build_catalog.build_index([b], cats, {})


def test_repo_catalog_publishes_every_removed_name():
    import json

    names = set(load_yaml(ROOT / "third_party" / "aliases.yaml").get("deprecated") or {})
    published = json.loads((ROOT / "catalog" / "skills.json").read_text(encoding="utf-8")).get("removed", {})
    assert names == set(published)


def test_unknown_name_still_errors():
    with pytest.raises(ValueError, match="unknown skill"):
        _catalog().select(names=["nope"])


def test_skills_sh_config_retires_every_old_name():
    """skills.sh keeps old listings, so each former name must be redirected or hidden there."""
    import json

    data = load_yaml(ROOT / "third_party" / "aliases.yaml")
    config = json.loads((ROOT / "skills.sh.json").read_text(encoding="utf-8"))
    assert config["redirects"] == data["aliases"]
    assert set(config["hidden"]) == set(data["deprecated"])
    live = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
    assert set(config["redirects"].values()) <= live
    assert not live & (set(config["redirects"]) | set(config["hidden"]))


def test_docs_config_redirects_former_pages_and_keeps_the_rest():
    text = '{\n  "name": "x",\n  "pages": ["a", "b"]\n}\n'
    index = {"aliases": {"old": "new"}, "removed": {"gone": "why"}}
    out = build_catalog.build_docs_config(text, index)
    assert json.loads(out)["redirects"] == [
        {"source": "/skills/gone", "destination": "/skills"},
        {"source": "/skills/old", "destination": "/skills/new"},
    ]
    assert '"pages": ["a", "b"]' in out  # hand-written formatting is untouched
    assert build_catalog.build_docs_config(out, index) == out
    assert build_catalog.build_docs_config(out, {}) == text
    with pytest.raises(ValueError, match="last setting"):
        build_catalog.build_docs_config('{\n  "redirects": [],\n  "name": "x"\n}\n', index)


def test_leftover_docs_finds_pages_without_a_skill(tmp_path):
    for name in ("index", "live", "gone"):
        (tmp_path / f"{name}.md").write_text("x", encoding="utf-8")
    assert build_catalog.leftover_docs({"live"}, tmp_path) == [tmp_path / "gone.md"]


def test_every_docs_page_has_a_skill_and_every_former_page_redirects():
    names = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
    assert build_catalog.leftover_docs(names, ROOT / "docs" / "skills") == []
    index = json.loads((ROOT / "catalog" / "skills.json").read_text(encoding="utf-8"))
    config = json.loads((ROOT / "docs" / "docs.json").read_text(encoding="utf-8"))
    sources = {r["source"].removeprefix("/skills/") for r in config["redirects"]}
    assert sources == set(index["aliases"]) | set(index["removed"])
