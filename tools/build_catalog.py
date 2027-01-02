"""Generate every derived artifact from skills/ and third_party/.

Outputs (all committed except docs pages):
    .claude-plugin/marketplace.json   Claude Code plugin marketplace (one plugin per category + bundles)
    .claude-plugin/plugin.json        Claude Code manifest for the full collection (required by the plugin directory)
    plugin.json                       Agent Plugins 1.0 manifest (Codex, Cursor, Copilot, gh skill)
    .codex-plugin/plugin.json         Codex plugin manifest (read by the awesome-codex-plugins catalog and Codex)
    catalog/skills.json               machine-readable index used by the CLI and docs
    catalog/graph.json                skills/categories knowledge graph (nodes + edges)
    catalog/graph.graphml             same graph as GraphML (Gephi, yEd, NetworkX, graph tools)
    skills.sh.json                    skills.sh groupings, plus redirects/hidden for former skill names
    web/public/_redirects             website redirects from former skill pages
    skills/research-agent-skills/references/catalog.md  bundled offline skill index
    THIRD_PARTY_NOTICES.md            upstream copyright + license notices for imported skills
    skills/THIRD_PARTY_NOTICES.md, skills/LICENSE  copies that ship with marketplace bundles
    README.md                         skill count (and catalog tables, if <!-- catalog:start/end --> markers exist)
    docs/skills/*.md                  (with --docs) one page per skill for the documentation site;
                                      pages of merged or removed skills are deleted
    docs/docs.json                    only its `redirects`: former skill pages to their successors

Usage:
    uv run tools/build_catalog.py           # write outputs
    uv run tools/build_catalog.py --check   # exit 1 if any committed output is stale (CI)
    uv run tools/build_catalog.py --docs    # also generate docs/skills pages
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (  # noqa: E402
    BRAND,
    DOCS_URL,
    PROJECT_NAME,
    REPO_SLUG,
    REPO_URL,
    ROOT,
    THIRD_PARTY,
    Skill,
    load_skills,
    load_yaml,
    write_text,
)

VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
MARKETPLACE_NAME = "research-agent-skills"
SKILLS_JSON = "skills.json"
SCHEMA_KEY = "$schema"
KEYWORDS = [
    "agent-skills", "claude-code", "codex", "cursor", "gemini-cli", "research", "scientific-writing",
    "research-paper", "literature-review", "citations", "latex", "academic-writing", "peer-review",
    "bioinformatics", "cheminformatics", "machine-learning", "llm", "ai-agents",
]
BUNDLES = {
    "research-essentials": ("Everything for writing and publishing research: paper writing, journal formats, "
                            "literature review, citations, ideation and figures.",
                            ["research-writing", "journal-formats", "literature-review", "ideation-and-design",
                             "visualization-and-presentation"]),
}
CURATED_BUNDLES = {
    "ml-research": ("Machine learning experiments, training, evaluation and reproducible papers.", [
        "ml-paper-writing", "exploratory-data-analysis", "scikit-learn", "pytorch-lightning",
        "transformers", "ml-training-recipes", "huggingface-accelerate", "evaluating-llms-harness",
        "shap", "statistical-analysis", "reproducibility-statement", "academic-plotting",
    ]),
    "ai-research": ("AI agents, language models, retrieval, evaluation and research papers.", [
        "ml-paper-writing", "dspy", "structured-llm-output", "llm-app-frameworks", "paper-corpus-rag",
        "research-knowledge-graph", "research-skill-creator", "autoresearch",
        "evaluating-llms-harness", "transformer-lens-interpretability", "citation-verification",
        "reproducibility-statement",
    ]),
    "biology-research": ("Genomics and bioinformatics, from data analysis to publication.", [
        "anndata", "biopython", "scanpy", "scvi-tools", "pydeseq2", "pathway-enrichment",
        "nextflow", "database-lookup", "statistical-analysis", "scientific-visualization",
        "citation-verification", "scientific-writing",
    ]),
    "chemistry-research": ("Cheminformatics, molecular modelling and research reporting.", [
        "rdkit", "datamol", "deepchem", "medchem", "molecular-dynamics", "pymatgen",
        "statistical-analysis", "scientific-visualization", "citation-verification", "scientific-writing",
    ]),
    "medicine-research": ("Clinical and biomedical evidence, imaging, systematic reviews and writing.", [
        "clinical-reports", "pydicom", "pathml", "pyhealth", "systematic-review-prisma",
        "statistical-analysis", "citation-verification", "literature-review", "scientific-writing",
        "reproducibility-statement",
    ]),
    "physics-research": ("Physics, astronomy, quantum computing, materials and reproducible figures.", [
        "astropy", "qiskit", "qutip", "pymatgen", "sympy", "matlab",
        "scientific-visualization", "statistical-analysis", "reproducibility-statement",
        "citation-verification", "scientific-writing",
    ]),
    "social-science-research": ("Psychology, sociology, economics, education and political science research.", [
        "qualitative-coding", "interview-transcription-diarization", "preregistration-osf",
        "registered-reports", "mixed-effects-models", "causal-inference-panel",
        "statistical-power", "meta-analysis", "r-tidyverse-analysis", "irb-ethics-application",
        "apa7", "replication-package",
    ]),
}

DIRECTORY_GROUPS = [
    ("Academic writing", "Papers, theses, citations, literature reviews and journal formats.",
     ["research-writing", "journal-formats", "literature-review"]),
    ("Research methods", "Research design, data sources, knowledge retrieval and automation.",
     ["ideation-and-design", "knowledge-and-rag", "scientific-databases", "research-automation",
      "reproducibility-and-research-software"]),
    ("Machine learning", "Data science, model training, evaluation and deployment.",
     ["data-science-and-ml", "ml-training", "ml-evaluation-and-safety", "ml-inference-and-ops"]),
    ("Artificial intelligence", "Language models, agents and multimodal research.",
     ["llm-applications", "multimodal-and-emerging"]),
    ("Biology", "Bioinformatics, life sciences and lab automation.",
     ["life-sciences", "lab-automation"]),
    ("Chemistry", "Cheminformatics, drug discovery and molecular research.",
     ["chemistry-and-drug-discovery"]),
    ("Medicine", "Clinical, biomedical and health research.",
     ["clinical-and-health"]),
    ("Physics", "Physics, astronomy, quantum and materials science.",
     ["physical-sciences"]),
    ("Mathematics", "Proof assistants and machine-checked mathematics.",
     ["mathematics-and-formal-methods"]),
    ("Figures and slides", "Scientific visualization, schematics and presentations.",
     ["visualization-and-presentation"]),
]


def bundle_definitions(skills: list[Skill]) -> dict[str, dict]:
    """Handle bundle definitions."""
    known = {s.name for s in skills}
    out = {name: {"description": description, "categories": categories, "skills": []}
           for name, (description, categories) in BUNDLES.items()}
    for name, (description, names) in CURATED_BUNDLES.items():
        missing = set(names) - known
        if missing:
            raise ValueError(f"{name} references missing skills: {', '.join(sorted(missing))}")
        retired = sorted(s.name for s in skills if s.name in names and s.metadata.get("status") == "deprecated")
        if retired:
            raise ValueError(f"{name} lists deprecated skills (use the superseding skill): {', '.join(retired)}")
        out[name] = {"description": description, "categories": [], "skills": names}
    return out


def bundle_skill_names(bundle: dict, index: dict) -> list[str]:
    """Handle bundle skill names."""
    cats = set(bundle["categories"])
    return sorted(set(bundle["skills"]) | {e["name"] for e in index["skills"]
                                            if e["category"] in cats and e.get("status") != "deprecated"})
CATALOG_START, CATALOG_END = "<!-- catalog:start -->", "<!-- catalog:end -->"
COUNT_RE = re.compile(r"<!-- count -->\d+\+?<!-- /count -->")
SKILLS_BADGE_RE = re.compile(r"(img\.shields\.io/badge/skills-)\d+(-)")


def _json(data: object) -> str:
    """Handle json."""
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def _first_sentence(text: str, limit: int = 160) -> str:
    """Handle first sentence."""
    text = " ".join(text.split())
    m = re.match(r"(.+?[.!?])(\s|$)", text)
    s = m.group(1) if m else text
    return s if len(s) <= limit else s[: limit - 1].rstrip() + "…"


def load_aliases(skills: list[Skill], path: Path | None = None) -> dict[str, str]:
    """Read third_party/aliases.yaml (old name -> new name) and reject bad entries."""
    path = path or THIRD_PARTY / "aliases.yaml"
    data = load_yaml(path) if path.exists() else {}
    aliases = dict((data or {}).get("aliases") or {})
    live = {s.name: s for s in skills}
    for old, new in aliases.items():
        if old in live:
            raise ValueError(f"alias '{old}' is still a skill: deprecate it with metadata.superseded-by instead")
        if new not in live:
            raise ValueError(f"alias '{old}' points to unknown skill '{new}'")
        if live[new].metadata.get("status") == "deprecated":
            raise ValueError(f"alias '{old}' points to deprecated skill '{new}'")
    return dict(sorted(aliases.items()))


def load_removed(skills: list[Skill], path: Path | None = None) -> dict[str, str]:
    """Read the `deprecated:` section of aliases.yaml (removed name -> reason) so installers can explain it."""
    path = path or THIRD_PARTY / "aliases.yaml"
    data = load_yaml(path) if path.exists() else {}
    removed = {str(k): " ".join(str(v or "").split()) for k, v in dict((data or {}).get("deprecated") or {}).items()}
    live = {s.name for s in skills}
    for old in removed:
        if old in live:
            raise ValueError(f"removed name '{old}' is still a skill")
    return dict(sorted(removed.items()))


def lifecycle(s: Skill, known: dict[str, Skill]) -> dict:
    """status / superseded_by fields for a catalog entry; empty for active skills. Rejects bad metadata."""
    md = s.metadata
    status = str(md.get("status", "active") or "active")
    target = str(md.get("superseded-by", "") or "")
    if status not in ("active", "deprecated"):
        raise ValueError(f"{s.name}: metadata.status must be active or deprecated, got '{status}'")
    if target and status != "deprecated":
        raise ValueError(f"{s.name}: superseded-by needs status: deprecated")
    if status == "deprecated":
        if target not in known:
            raise ValueError(f"{s.name}: superseded-by '{target}' is not a skill")
        if known[target].metadata.get("status") == "deprecated":
            raise ValueError(f"{s.name}: superseded-by '{target}' is itself deprecated")
        return {"status": "deprecated", "superseded_by": target}
    return {}


def build_index(
    skills: list[Skill], cats: dict, manifest: dict, aliases: dict[str, str] | None = None,
    removed: dict[str, str] | None = None,
) -> dict:
    """Build index."""
    known = {s.name: s for s in skills}
    origin = {s["name"]: s["rewrite_status"] for s in manifest.get("skills", [])}
    # Hosts that carry upstream text (folded skills or a protected rewrite) are adapted, not original.
    for s in manifest.get("skills", []):
        if s["rewrite_status"] == "merged":
            origin[s["merged_into"]] = "imported"
        elif s.get("retains_upstream_content"):
            origin[s["name"]] = "imported"
    entries = []
    for s in skills:
        md = s.metadata
        entries.append({
            "name": s.name,
            "description": " ".join(str(s.meta.get("description", "")).split()),
            "category": s.category,
            "version": md.get("version", ""),
            "license": s.meta.get("license", ""),
            "compatibility": s.meta.get("compatibility", ""),
            "tags": [t.strip() for t in str(md.get("tags", "")).split(",") if t.strip()],
            "path": f"skills/{s.path.name}",
            "has_scripts": (s.path / "scripts").is_dir(),
            "origin": "original" if origin.get(s.name, "original") == "original" else "adapted",
            **lifecycle(s, known),
        })
    extra = {"aliases": aliases} if aliases else {}
    if removed:
        extra["removed"] = removed
    return {
        "name": MARKETPLACE_NAME,
        "version": VERSION,
        "repository": REPO_URL,
        "categories": [{"id": k, "description": v, "count": sum(e["category"] == k for e in entries)}
                       for k, v in cats["categories"].items()],
        "bundles": bundle_definitions(skills),
        **extra,
        "skills": entries,
    }


def _preferred_spelling(counts: dict[str, int]) -> str:
    """Pick the most common spelling of a tag, preferring non-title-case and then alphabetical order."""
    return min(counts, key=lambda s: (-counts[s], s.istitle(), s))


def _top_tags(names: list[str], index: dict, limit: int = 8) -> list[str]:
    """Most frequent skill tags across a plugin's skills (case-insensitive, most common spelling wins)."""
    wanted = set(names)
    variants: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for e in index["skills"]:
        if e["name"] in wanted:
            for tag in e["tags"]:
                variants[tag.lower()][tag] += 1
    counts = {key: sum(v.values()) for key, v in variants.items()}
    ranked = sorted(counts, key=lambda t: (-counts[t], t))
    return [_preferred_spelling(variants[t]) for t in ranked[:limit]]


def _plugin_entry(name: str, description: str, skill_names: list[str], index: dict) -> dict:
    """Build one marketplace bundle.

    The source is `./skills`, not `./`: a bundle that shares a folder with .claude-plugin/plugin.json either fails to
    load (`strict: false`) or gains all skills (`strict: true`).
    """
    return {"name": name, "description": description, "version": VERSION,
            "author": {"name": BRAND, "url": REPO_URL}, "homepage": DOCS_URL, "repository": REPO_URL,
            "license": "MIT", "category": "research", "keywords": _top_tags(skill_names, index),
            "source": "./skills", "strict": False, "skills": [f"./{n}" for n in skill_names]}


def build_marketplace(index: dict) -> dict:
    """Build marketplace."""
    by_cat: dict[str, list[str]] = defaultdict(list)
    for e in index["skills"]:
        by_cat[e["category"]].append(e["path"].removeprefix("skills/"))
    plugins = []
    for bundle, definition in index["bundles"].items():
        plugins.append(_plugin_entry(bundle, definition["description"], bundle_skill_names(definition, index), index))
    for cat in index["categories"]:
        if by_cat.get(cat["id"]):
            plugins.append(_plugin_entry(cat["id"], f"{cat['description']}.", sorted(by_cat[cat["id"]]), index))
    return {
        "name": MARKETPLACE_NAME,
        "owner": {"name": BRAND, "url": REPO_URL},
        "metadata": {"description": f"{PROJECT_NAME}: {len(index['skills'])} agent skills for scientific research, "
                                    "paper writing, literature review and domain science.",
                     "version": VERSION},
        "plugins": plugins,
    }


def build_plugin_manifest(index: dict) -> dict:
    """Build plugin manifest."""
    return {
        SCHEMA_KEY: "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "name": MARKETPLACE_NAME,
        "version": VERSION,
        "description": (f"{len(index['skills'])} Agent Skills for researchers: scientific and research paper writing, "
                        "journal formats, literature review, citations, data science, ML research and domain science."),
        "author": {"name": BRAND, "url": REPO_URL},
        "homepage": DOCS_URL,
        "repository": REPO_URL,
        "license": "MIT",
        "keywords": KEYWORDS,
    }


def build_claude_manifest(index: dict) -> dict:
    """Build the Claude Code manifest, which the plugin directory requires at .claude-plugin/plugin.json.

    It lists no skills because Claude Code finds the `skills/` folder by default.
    """
    manifest = build_plugin_manifest(index)
    manifest.pop(SCHEMA_KEY)
    manifest["displayName"] = PROJECT_NAME
    return manifest


def build_codex_manifest(index: dict) -> dict:
    """Build codex manifest."""
    manifest = build_plugin_manifest(index)
    manifest.pop(SCHEMA_KEY)
    manifest["skills"] = "./skills/"
    manifest["interface"] = {
        "displayName": "Research Agent Skills",
        "shortDescription": "Skills for the full academic research lifecycle",
        "longDescription": (f"{len(index['skills'])} independently installable skills for literature and PRISMA "
                            "reviews, hypotheses, experimental design, data analysis, paper and thesis writing, "
                            "journal formatting, citation verification and peer review."),
        "developerName": BRAND,
        "category": "Research",
        "capabilities": ["Read", "Write"],
        "websiteURL": DOCS_URL,
        "composerIcon": "./assets/icon.svg",
        "logo": "./assets/icon.svg",
        "brandColor": "#165D74",
    }
    return manifest


SKILLS_SH_MAX_REDIRECTS = 200


def build_skills_sh_config(index: dict) -> dict:
    """Build skills sh config."""
    category_ids = {c["id"] for c in index["categories"]}
    grouped_ids = {category for _, _, categories in DIRECTORY_GROUPS for category in categories}
    if category_ids != grouped_ids:
        raise ValueError(f"skills.sh category mapping differs: {category_ids ^ grouped_ids}")
    featured = "research-agent-skills"
    if featured not in {entry["name"] for entry in index["skills"]}:
        raise ValueError(f"missing collection skill: {featured}")
    groups = [{"title": "Full collection", "description": "Research Agent Skills by Kalaris Labs.",
               "skills": [featured]}]
    seen = {featured}
    for title, description, categories in DIRECTORY_GROUPS:
        names = [entry["name"] for entry in index["skills"]
                 if entry["category"] in categories and entry["name"] not in seen]
        seen.update(names)
        groups.append({"title": title, "description": description, "skills": names})
    missing = {entry["name"] for entry in index["skills"]} - seen
    if missing:
        raise ValueError(f"skills.sh grouping omits: {', '.join(sorted(missing))}")
    config = {SCHEMA_KEY: "https://skills.sh/schemas/skills.sh.schema.json",
              "notGrouped": "bottom", "groupings": groups}
    # skills.sh keeps listing skills that left the repository. Redirects send an old name to its successor and merge
    # the install counts; hidden retires names that have no successor. https://skills.sh/docs/customize
    if index.get("removed"):
        config["hidden"] = sorted(index["removed"])
    if index.get("aliases"):
        if len(index["aliases"]) > SKILLS_SH_MAX_REDIRECTS:
            raise ValueError(f"skills.sh ignores redirect maps over {SKILLS_SH_MAX_REDIRECTS} entries")
        config["redirects"] = dict(sorted(index["aliases"].items()))
    return config


def build_web_redirects(index: dict) -> str:
    """Cloudflare `_redirects` rules so website links to a former skill page reach its successor."""
    return "".join(f"/skills/{old}{slash} /skills/{new} 301\n"
                   for old, new in sorted(index.get("aliases", {}).items()) for slash in ("", "/"))


DOCS_REDIRECTS_RE = re.compile(r',\n  "redirects": \[.*?\n  \](?=\n\}\s*$)', re.DOTALL)


def build_docs_config(text: str, index: dict) -> str:
    """docs.json with redirects from every former skill page: to its successor, or to the skill list if removed.

    Only the generated `redirects` block (always last) changes, so the hand-written part keeps its formatting.
    """
    targets = dict.fromkeys(index.get("removed", {}), "/skills")
    targets |= {old: f"/skills/{new}" for old, new in index.get("aliases", {}).items()}
    rows = ",\n".join(f"    {json.dumps({'source': f'/skills/{old}', 'destination': target})}"
                      for old, target in sorted(targets.items()))
    base = DOCS_REDIRECTS_RE.sub("", text).rstrip()
    if "redirects" in json.loads(base):
        raise ValueError("docs/docs.json: keep the generated `redirects` as the last setting, formatted as generated")
    if not rows:
        return base + "\n"
    return base.removesuffix("}").rstrip() + f',\n  "redirects": [\n{rows}\n  ]\n}}\n'


def leftover_docs(names: set[str], folder: Path) -> list[Path]:
    """Skill pages in `folder` whose skill no longer exists."""
    return sorted(p for p in folder.glob("*.md") if p.stem != "index" and p.stem not in names)


def build_collection_reference(index: dict) -> str:
    """Build collection reference."""
    lines = ["# Research Agent Skills index", "",
             f"{len(index['skills']) - 1} specialist skills in this Kalaris Labs collection.",
             "Select a specialist by the research task; install the full collection only when requested.", ""]
    for title, _, categories in DIRECTORY_GROUPS:
        lines += [f"## {title}", ""]
        lines += [f"- `{entry['name']}` — {_first_sentence(entry['description'])}"
                  for entry in index["skills"]
                  if entry["category"] in categories and entry["name"] != "research-agent-skills"]
        lines.append("")
    return "\n".join(lines)


SKILL_REF_RE = re.compile(r"`([a-z0-9]+(?:-[a-z0-9]+)+)`")


def build_graph(skills: list[Skill], index: dict) -> dict:
    """Build graph."""
    names = {s.name for s in skills}
    nodes = [{"id": f"category:{c['id']}", "type": "category", "label": c["id"], "description": c["description"]}
             for c in index["categories"]]
    edges = []
    for s, e in zip(skills, index["skills"], strict=True):
        nodes.append({"id": f"skill:{s.name}", "type": "skill", "label": s.name, "description": e["description"],
                      "category": e["category"], "path": e["path"]})
        edges.append({"source": f"skill:{s.name}", "target": f"category:{e['category']}", "type": "in_category"})
        refs = {m for m in SKILL_REF_RE.findall(s.body) if m in names and m != s.name}
        edges.extend({"source": f"skill:{s.name}", "target": f"skill:{r}", "type": "references"} for r in sorted(refs))
    return {"directed": True, "generator": f"{MARKETPLACE_NAME} {VERSION}", "nodes": nodes, "edges": edges}


def graph_to_graphml(graph: dict) -> str:
    """Handle graph to graphml."""
    keys = [("type", "node"), ("label", "node"), ("description", "node"), ("category", "node"), ("path", "node"),
            ("type", "edge")]
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<graphml xmlns="http://graphml.graphdrawing.org/xmlns">']
    for i, (k, scope) in enumerate(keys):
        out.append(f'  <key id="{scope[0]}{i}" for="{scope}" attr.name="{k}" attr.type="string"/>')
    out.append('  <graph id="research-agent-skills" edgedefault="directed">')
    for n in graph["nodes"]:
        out.append(f'    <node id="{escape(n["id"], {chr(34): "&quot;"})}">')
        for i, (k, scope) in enumerate(keys):
            if scope == "node" and n.get(k):
                out.append(f'      <data key="n{i}">{escape(str(n[k]))}</data>')
        out.append("    </node>")
    for j, e in enumerate(graph["edges"]):
        out.append(f'    <edge id="e{j}" source="{escape(e["source"])}" target="{escape(e["target"])}">'
                   f'<data key="e5">{e["type"]}</data></edge>')
    out += ["  </graph>", "</graphml>", ""]
    return "\n".join(out)


def build_notices(manifest: dict) -> str:
    """Build notices."""
    by_source: dict[str, set[str]] = defaultdict(set)
    folded: dict[str, list[str]] = defaultdict(list)
    for s in manifest.get("skills", []):
        if s["rewrite_status"] == "imported" or s.get("retains_upstream_content"):
            by_source[s["source"]].add(s["name"])
        elif s["rewrite_status"] == "merged":
            by_source[s["source"]].add(s["merged_into"])
            folded[s["source"]].append(f"`{s['name']}` -> `{s['merged_into']}`")
    lines = [
        "# Third-Party Notices",
        "",
        f"{PROJECT_NAME} is © {BRAND} and distributed under the MIT License (see `LICENSE`).",
        "",
        "Some skills in `skills/` are adapted from third-party projects licensed under the MIT License. "
        "As that license requires, their copyright and permission notices are reproduced below and in `LICENSES/`. "
        "Per-skill provenance (source path and pinned revision) is recorded in `third_party/upstream-manifest.json`.",
        "",
        "Individual skills may also describe or bundle material under its own license (for example LaTeX "
        "templates from publishers, or the `license:` field in a skill's frontmatter naming the license of the "
        "software it documents). Those terms apply to that material.",
        "",
    ]
    for src in manifest.get("sources", []):
        names = sorted(by_source.get(src["id"], []))
        if not names:
            continue
        lic = (ROOT / src["license_file"]).read_text(encoding="utf-8").strip()
        lines += [f"## {src['repo'].removesuffix('.git').split('github.com/')[-1]}", "",
                  f"- Source: {src['repo'].removesuffix('.git')} (revision `{src['ref'][:12]}`)",
                  f"- {src['copyright']}",
                  f"- Skills ({len(names)}): {', '.join(f'`{n}`' for n in names)}",
                  *([f"- Folded into the skills above: {', '.join(sorted(folded[src['id']]))}"]
                    if folded.get(src["id"]) else []), "",
                  "```text", lic, "```", ""]
    return "\n".join(lines).rstrip() + "\n"


def _plain_dashes(text: str) -> str:
    """README style: no em or en dashes. A spaced dash becomes a colon, an unspaced en dash a hyphen."""
    return text.replace(" \u2014 ", ": ").replace(" \u2013 ", ": ").replace("\u2014", ": ").replace("\u2013", "-")


def _readme_blurb(description: str) -> str:
    """One table cell: first sentence, pipes escaped, dashes plain."""
    return _plain_dashes(_first_sentence(description).replace('|', '/'))


def build_readme_catalog(index: dict) -> str:
    """Build readme catalog."""
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for e in index["skills"]:
        by_cat[e["category"]].append(e)
    parts = [CATALOG_START, ""]
    for cat in index["categories"]:
        items = by_cat.get(cat["id"])
        if not items:
            continue
        parts += [f"<details><summary><b>{cat['id']}</b> ({len(items)}) · {cat['description']}</summary>", "",
                  "| Skill | What it does |", "|---|---|"]
        parts += [f"| [`{e['name']}`]({e['path']}/SKILL.md) | {_readme_blurb(e['description'])} |" for e in items]
        parts += ["", "</details>", ""]
    parts.append(CATALOG_END)
    return "\n".join(parts)


def build_llms_txt(index: dict) -> str:
    """llms.txt (https://llmstxt.org): a Markdown index that AI search engines and agents can read."""
    raw = f"https://raw.githubusercontent.com/{REPO_SLUG}/main"
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for e in index["skills"]:
        by_cat[e["category"]].append(e)
    out = [f"# {PROJECT_NAME}", "",
           f"> {len(index['skills'])} open-source Agent Skills (SKILL.md) for academic research by {BRAND}: "
           "research paper and thesis writing without AI slop, journal formatting (Nature, Science, Cell, IEEE, "
           "ACM, Elsevier, Springer LNCS, PLOS, APA 7, arXiv), literature and systematic reviews (PRISMA 2020), "
           "citation verification, and 100+ scientific databases and analysis packages. "
           f"Install: `npx skills add {REPO_SLUG}` (skills.sh CLI; add `--all` for every skill or "
           "`--skill <name>` for specific ones). Not published as an npm package.",
           "", "## Docs", "",
           f"- [README]({raw}/README.md): overview, installation for Claude Code, Codex, Cursor, Gemini CLI, Copilot",
           f"- [Documentation guides]({DOCS_URL}): papers, theses, systematic reviews and installation",
           f"- [Machine-readable catalog]({raw}/catalog/skills.json): every skill with category and description",
           f"- [Full skill index]({raw}/llms-full.txt): every skill with full description, tags and install command",
           f"- [Benchmarks]({raw}/benchmarks/README.md): how skills are evaluated",
           f"- [Contributing]({raw}/CONTRIBUTING.md): first pull request, a prompt for contributing with your agent, "
           "checks and rules",
           f"- [Test a skill with your model]({raw}/benchmarks/community/README.md): run one benchmark and share "
           "the result",
           f"- [Good first issues](https://github.com/{REPO_SLUG}/contribute): open starter tasks", ""]
    for cat in index["categories"]:
        items = by_cat.get(cat["id"])
        if not items:
            continue
        out += [f"## {cat['id']}", ""]
        out += [f"- [{e['name']}]({raw}/{e['path']}/SKILL.md): {_first_sentence(e['description'], 200)}" for e in items]
        out.append("")
    return "\n".join(out)


def build_llms_full_txt(index: dict) -> str:
    """llms-full.txt: every skill's full description, tags and install command in one Markdown file."""
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for e in index["skills"]:
        by_cat[e["category"]].append(e)
    out = [f"# {PROJECT_NAME}: full skill index", "",
           f"> {len(index['skills'])} open-source Agent Skills for academic and scientific research by {BRAND}. "
           f"Repository: {REPO_URL}. Documentation: {DOCS_URL}. Install all: `npx skills add {REPO_SLUG}`.", ""]
    for cat in index["categories"]:
        items = by_cat.get(cat["id"])
        if not items:
            continue
        out += [f"## {cat['id']}", "", f"{cat['description']}.", ""]
        for e in items:
            out += [f"### {e['name']}", "", e["description"], ""]
            if e["tags"]:
                out += [f"Tags: {', '.join(e['tags'])}", ""]
            out += [f"Install: `npx skills add {REPO_SLUG} --skill {e['name']}` · "
                    f"Docs: {DOCS_URL}/skills/{e['name']} · Source: {REPO_URL}/tree/main/{e['path']}", ""]
    return "\n".join(out)


def update_readme(readme: str, index: dict) -> str:
    """Update readme."""
    if CATALOG_START in readme and CATALOG_END in readme:
        pre, rest = readme.split(CATALOG_START, 1)
        _, post = rest.split(CATALOG_END, 1)
        readme = pre + build_readme_catalog(index) + post
    readme = SKILLS_BADGE_RE.sub(rf"\g<1>{len(index['skills'])}\g<2>", readme)
    return COUNT_RE.sub(f"<!-- count -->{len(index['skills'])}<!-- /count -->", readme)


FIELD_PAGES = {
    "Academic writing": ("Write a research paper with AI", "/guides/write-a-research-paper"),
    "Machine learning": ("Skills for machine learning research", "/fields/machine-learning"),
    "Artificial intelligence": ("Skills for AI research", "/fields/artificial-intelligence"),
    "Biology": ("Skills for biology and bioinformatics", "/fields/biology"),
    "Chemistry": ("Skills for chemistry and drug discovery", "/fields/chemistry"),
    "Medicine": ("Skills for medicine and clinical research", "/fields/medicine"),
    "Physics": ("Skills for physics and astronomy", "/fields/physics"),
    "Social sciences": ("Skills for psychology, sociology, economics and education", "/fields/social-sciences"),
}


def _meta_description(text: str, limit: int = 160) -> str:
    """Whole sentences up to `limit` characters; otherwise cut at a word boundary."""
    text = " ".join(text.split())
    out = ""
    for sentence in re.findall(r"(?:.+?[.!?](?:\s|$)|.+$)", text):
        if len(out) + len(sentence) > limit:
            break
        out += sentence
    out = out.strip()
    if out:
        return out
    return text[: limit - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def _mdx_safe(text: str) -> str:
    """Escape characters that MDX would parse as JSX or expressions; renders identically in Markdown.

    Inline code spans are left alone: MDX treats them literally, and escaping there would show
    backslashes in copied code (``{...}`` would become ``\\{...\\}``).
    """
    parts = re.split(r"(`[^`]*`)", " ".join(text.split()))
    return "".join(p if p.startswith("`") and p.endswith("`") and len(p) > 1
                   else p.replace("<", "&lt;").replace("{", "\\{").replace("}", "\\}") for p in parts)


def _example_prompts(name: str, limit: int = 3) -> list[str]:
    """Handle example prompts."""
    path = ROOT / "evals" / name / "evals.json"
    if not path.exists():
        return []
    evals = json.loads(path.read_text(encoding="utf-8")).get("evals", [])
    return [ev["prompt"] for ev in evals if ev.get("should_trigger", True) and ev.get("prompt")][:limit]


def _related(name: str, graph: dict, limit: int = 8) -> list[str]:
    """Handle related."""
    me = f"skill:{name}"
    out: list[str] = []
    for edge in graph["edges"]:
        if edge["type"] != "references":
            continue
        if edge["source"] == me:
            other = edge["target"]
        elif edge["target"] == me:
            other = edge["source"]
        else:
            other = None
        if other and other.removeprefix("skill:") not in out:
            out.append(other.removeprefix("skill:"))
    return out[:limit]


def build_skill_page(e: dict, graph: dict) -> str:
    """Build skill page."""
    name, category = e["name"], e["category"]
    group = next((title for title, _, cats in DIRECTORY_GROUPS if category in cats), None)
    lines = [
        "---",
        f"title: \"{name} — AI agent skill for {category.replace('-', ' ')}\"",
        f"description: {json.dumps(_meta_description(e['description']), ensure_ascii=False)}",
    ]
    if e["tags"]:
        lines.append(f"keywords: {json.dumps(e['tags'], ensure_ascii=False)}")
    lines += [
        "---", "",
        f"# `{name}`", "",
        f"**Category:** [{category}](/skills#{category}) · **License:** {e['license'] or 'MIT'} · "
        f"**Version:** {e['version']}" + (" · **Includes scripts**" if e["has_scripts"] else ""), "",
    ]
    if e["tags"]:
        lines += ["**Tags:** " + ", ".join(_mdx_safe(t) for t in e["tags"]), ""]
    lines += ["## When to use it", "", _mdx_safe(e["description"]), ""]
    prompts = _example_prompts(name)
    if prompts:
        lines += ["## Example requests", "", "Ask your agent in plain language, for example:", ""]
        lines += [f"- *\"{_mdx_safe(p)}\"*" for p in prompts]
        lines.append("")
    lines += [
        "## Install", "",
        "```bash",
        "# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)",
        f"npx skills add {REPO_SLUG} --skill {name}",
        "",
        "# GitHub CLI",
        f"gh skill install {REPO_SLUG} {name}",
        "```", "",
        f"In Claude Code you can also add the marketplace with `/plugin marketplace add {REPO_SLUG}` and install "
        f"the whole `{category}` category with `/plugin install {category}@{MARKETPLACE_NAME}`.", "",
    ]
    related = _related(name, graph)
    if related or group in FIELD_PAGES:
        lines += ["## Related", ""]
        lines += [f"- [`{r}`](/skills/{r})" for r in related]
        if group in FIELD_PAGES:
            label, href = FIELD_PAGES[group]
            lines.append(f"- [{label}]({href})")
        lines.append("")
    lines += [
        "## Full playbook", "",
        f"Read [SKILL.md]({REPO_URL}/blob/main/{e['path']}/SKILL.md) for the complete workflow, "
        "references and any scripts. The agent installer copies the full skill folder.",
        "",
    ]
    return "\n".join(lines)


def build_docs(skills: list[Skill], index: dict, graph: dict) -> dict[Path, str]:
    """Build docs."""
    pages: dict[Path, str] = {}
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for s, e in zip(skills, index["skills"], strict=True):
        by_cat[e["category"]].append(e)
        pages[ROOT / "docs" / "skills" / f"{s.name}.md"] = build_skill_page(e, graph)
    idx = ["---", "title: Research Agent Skills for Academia | Kalaris Labs",
           (f"description: Browse {len(skills)} AI agent skills for academic writing and scientific research "
            "across AI, machine learning, biology, chemistry, medicine and physics."),
           "---", "", f"# {len(skills)} research agent skills for academia", "",
           "Install one skill with `npx skills add KalarisLabs/research-agent-skills --skill <name>`, "
           "or [choose from the full collection](/getting-started/installation).", ""]
    for cat in index["categories"]:
        if by_cat.get(cat["id"]):
            idx += [f"## {cat['id']}", "", f"{cat['description']}.", ""]
            idx += [f"- [`{e['name']}`](/skills/{e['name']}) — {_first_sentence(e['description'])}"
                    for e in by_cat[cat["id"]]]
            idx.append("")
    pages[ROOT / "docs" / "skills" / "index.md"] = "\n".join(idx)
    return pages


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="fail if committed outputs are out of date")
    ap.add_argument("--docs", action="store_true", help="also generate docs/skills pages")
    args = ap.parse_args(argv)

    skills = load_skills()
    cats = load_yaml(THIRD_PARTY / "categories.yaml")
    manifest_path = THIRD_PARTY / "upstream-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    index = build_index(skills, cats, manifest, load_aliases(skills), load_removed(skills))
    graph = build_graph(skills, index)
    readme_path = ROOT / "README.md"
    docs_config = ROOT / "docs" / "docs.json"
    leftovers = leftover_docs({s.name for s in skills}, ROOT / "docs" / "skills")

    outputs: dict[Path, str] = {
        ROOT / ".claude-plugin" / "marketplace.json": _json(build_marketplace(index)),
        ROOT / ".claude-plugin" / "plugin.json": _json(build_claude_manifest(index)),
        ROOT / "plugin.json": _json(build_plugin_manifest(index)),
        ROOT / ".codex-plugin" / "plugin.json": _json(build_codex_manifest(index)),
        ROOT / "catalog" / SKILLS_JSON: _json(index),
        ROOT / "web" / "public" / SKILLS_JSON: _json(index),
        ROOT / "src" / "research_agent_skills" / "data" / SKILLS_JSON: _json(index),
        ROOT / "catalog" / "graph.json": _json(graph),
        ROOT / "catalog" / "graph.graphml": graph_to_graphml(graph),
        ROOT / "skills.sh.json": _json(build_skills_sh_config(index)),
        ROOT / "web" / "public" / "_redirects": build_web_redirects(index),
        ROOT / "skills" / "research-agent-skills" / "references" / "catalog.md": build_collection_reference(index),
        ROOT / "THIRD_PARTY_NOTICES.md": build_notices(manifest),
        # Claude Code installs only skills/ for a marketplace bundle, so the license texts must travel with it.
        ROOT / "skills" / "THIRD_PARTY_NOTICES.md": build_notices(manifest),
        ROOT / "skills" / "LICENSE": (ROOT / "LICENSE").read_text(encoding="utf-8"),
        ROOT / "llms.txt": build_llms_txt(index),
        ROOT / "docs" / "llms.txt": build_llms_txt(index),
        ROOT / "web" / "public" / "llms.txt": build_llms_txt(index),
        ROOT / "llms-full.txt": build_llms_full_txt(index),
        docs_config: build_docs_config(docs_config.read_text(encoding="utf-8"), index),
    }
    # Plain-text skill lists for the shell installers' no-Node fallback.
    for cat in index["categories"]:
        names = [e["name"] for e in index["skills"]
                 if e["category"] == cat["id"] and e.get("status") != "deprecated"]
        outputs[ROOT / "catalog" / "lists" / f"{cat['id']}.txt"] = "".join(f"{n}\n" for n in names)
    for bundle, definition in index["bundles"].items():
        names = bundle_skill_names(definition, index)
        outputs[ROOT / "catalog" / "lists" / f"{bundle}.txt"] = "".join(f"{n}\n" for n in names)
    outputs[ROOT / "catalog" / "lists" / "all.txt"] = "".join(
        f"{e['name']}\n" for e in index["skills"] if e.get("status") != "deprecated")
    if readme_path.exists():
        outputs[readme_path] = update_readme(readme_path.read_text(encoding="utf-8"), index)

    if args.check:
        stale = [p.relative_to(ROOT).as_posix() for p, text in outputs.items()
                 if not p.exists() or p.read_text(encoding="utf-8") != text]
        if stale:
            print("stale generated files (run `uv run tools/build_catalog.py`):\n  " + "\n  ".join(stale))
            return 1
        if leftovers:
            print("docs pages without a skill (run `uv run tools/build_catalog.py --docs`):\n  "
                  + "\n  ".join(p.relative_to(ROOT).as_posix() for p in leftovers))
            return 1
        print(f"generated files up to date ({len(skills)} skills)")
        return 0

    if args.docs:
        outputs.update(build_docs(skills, index, graph))
        for page in leftovers:
            page.unlink()
    changed = [p.relative_to(ROOT).as_posix() for p, text in outputs.items() if write_text(p, text)]
    detail = (":\n  " + "\n  ".join(changed[:20])) if changed else ""
    print(f"{len(skills)} skills; {len(changed)} files updated{detail}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
