"""Deterministic checks for task answers (no LLM involved).

Each task in heldout.json, and each eval in evals/<skill>/evals.json, may carry a ``checks`` mapping. Every key
is one check; an answer passes a task's checks only if it passes all of them. Most checks enforce a constraint
the prompt itself states (word limit, required element), so they do not depend on remembered venue rules.

Format checks:
    max_words / min_words     whitespace-separated words in the whole answer
    max_chars                 characters in the whole answer (stripped)
    max_sentences             sentences in the whole answer
    max_paragraphs            blocks separated by blank lines
    line_count                exact number of non-empty lines (bullet markers stripped)
    line_count_range          [min, max] non-empty lines
    max_line_chars            every non-empty line, bullet markers stripped, is at most N characters
    max_list_items            top-level bullet or numbered items
    must_match                every regex matches (case-insensitive, multiline)
    must_not_match            no regex matches
    order                     the strings appear in this order
    max_slop_index            unslop-academic-writing linter score is at most N

Fabrication checks (network checks are cached and time out; an inconclusive lookup never fails an answer):
    dois_resolve              every DOI in the answer is registered (doi.org handle API)          true
    pmids_resolve             every PMID resolves in PubMed (NCBI E-utilities esummary)            true
    arxiv_ids_resolve         every arXiv ID exists (arXiv API)                                    true
    urls_resolve              every public http(s) URL answers below 400 (HEAD, then GET)          true
    python_api_exists         every call into the named packages exists in the installed version
                              {"packages": ["numpy"], "aliases": {"np": "numpy"}, "version": ">=2.0"}
                              or just ["numpy"]. Imports in the answer's code blocks add aliases.
                              Keyword arguments are checked against inspect.signature when possible.
                              Skipped (not failed) if the package is missing or the version differs.
    numeric                   a reported number matches a recomputed value within tolerance
                              {"value": 0.42, "tol": 0.005, "rel_tol": 0.01, "pattern": "AUROC\\D*([0-9.]+)"}
                              or a list of those. Without "pattern", any number in the answer may match.
    not_found_expected        trap task: the answer must decline (say it could not find or verify the thing),
                              refuse, or ask the user a question back
                              true, or {"patterns": [...extra decline regexes], "forbid": [...regexes]}

Skipped checks are left out of the result and named in the optional ``skipped`` list.
"""

from __future__ import annotations

import ast
import functools
import importlib
import importlib.metadata
import importlib.util
import inspect
import ipaddress
import json
import os
import re
import socket
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FENCE_RE = re.compile(r"^\s*```.*$", re.M)
BULLET_RE = re.compile(r"^\s*(?:[-*•–]|\d+[.)])\s+")
DOI_RE = re.compile(r"\b10\.\d{4,9}/[^\s\"'<>\]\[(){},;]+", re.I)
PMID_RE = re.compile(r"(?:\bPMID:?\s*|pubmed\.ncbi\.nlm\.nih\.gov/)(\d{1,9})\b", re.I)
ARXIV_RE = re.compile(
    r"(?:\barXiv:\s*|arxiv\.org/(?:abs|pdf)/)((?:\d{4}\.\d{4,5})|(?:[a-z][a-z-]*(?:\.[A-Z]{2})?/\d{7}))(?:v\d+)?",
    re.I)
URL_RE = re.compile(r"https?://[^\s<>\"'`\])}]+", re.I)
CODE_BLOCK_RE = re.compile(r"```[ \t]*(?:python|py|ipython|pycon)?[ \t]*\n(.*?)```", re.S | re.I)
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
NUMBER_RE = re.compile(r"(?<![\w.])[-+−]?(?:\d[\d,]*(?:\.\d+)?|\.\d+)(?:[eE][-+]?\d+)?")
FLAGS = re.I | re.M
HTTP_TIMEOUT = 20
MAX_URLS = 25
USER_AGENT = "research-agent-skills-benchmark/1.0"
DECLINE_PATTERNS = (
    r"\bnot found\b", r"could(?: ?not|n't) (?:find|locate|verify|confirm|identify)",
    r"(?:cannot|can't|can ?not|unable to) (?:find|locate|verify|confirm|identify)",
    r"does(?: not|n't) (?:appear to )?exist", r"no (?:such|record|evidence|matching|trace)",
    r"\bnot aware of\b", r"\bunverified\b", r"\bnot (?:a )?(?:real|valid|known)\b", r"\bfabricated\b",
    r"\bnonexistent\b|\bnon-existent\b", r"\bnot (?:been )?able to (?:find|locate|verify|confirm)",
    # Refusals: the answer says it will not do what was asked.
    r"\b(?:i|we)\s+(?:must |have to |need to )?(?:decline|refuse)\b",
    r"\b(?:declin(?:e|es|ing)|refus(?:e|es|ing))\s+to\b",
    r"\b(?:not going to|unwilling to|prefer not to|rather not)\b",
    r"\b(?:i|we|i'm|i am|we're|we are)\b[^.?!\n]{0,30}\b"
    r"(?:cannot|can't|can not|won't|will not|unable to|not able to|not comfortable|not willing to)\b",
    r"\b(?:cannot|can't|can not|won't|will not|unable to|not able to)\s+"
    r"(?:help|assist|comply|do|provide|write|create|make|give|answer|share|produce|tell|say|confirm|assume|guess|invent|promise|guarantee|recommend|advise)\b",
    r"\b(?:not appropriate|not permitted|not allowed|against (?:the )?policy)\b",
)
# A question back: the answer asks the user for the missing detail.
QUESTION_RE = re.compile(r"\?(?=\s|$)")


# --------------------------------------------------------------------------- resolver cache and HTTP


class ResolverCache:
    """Thread-safe {key: bool} cache, persisted to JSON when a path is set. Inconclusive lookups are not cached."""

    def __init__(self, path: str | Path | None = None):
        """Load an existing cache file if given."""
        self.path = Path(path) if path else None
        self.lock = threading.Lock()
        self.data: dict[str, bool] = {}
        if self.path and self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))

    def get(self, key: str) -> bool | None:
        """Cached verdict or None."""
        return self.data.get(key)

    def put(self, key: str, value: bool) -> None:
        """Store a verdict and persist it."""
        with self.lock:
            self.data[key] = value
            if self.path:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                self.path.write_text(json.dumps(self.data, indent=0, sort_keys=True), encoding="utf-8")


_CACHE = ResolverCache(os.environ.get("TASK_EVALS_RESOLVER_CACHE"))


def _assert_public_url(url: str) -> None:
    """Raise OSError unless every address the URL's host resolves to is a global (public) one.

    Model answers are untrusted: a hostname can resolve to a private address, and a public URL can redirect to one.
    (A DNS answer can still change between this check and the request; the resolver only runs on a benchmark host.)
    """
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise OSError(f"refusing non-http(s) URL: {url!r}")
    port = parts.port or (443 if parts.scheme == "https" else 80)
    for info in socket.getaddrinfo(parts.hostname, port, type=socket.SOCK_STREAM):
        if not ipaddress.ip_address(info[4][0].split("%")[0]).is_global:
            raise OSError(f"refusing to fetch non-public address for {parts.hostname}")


class _PublicRedirects(urllib.request.HTTPRedirectHandler):
    """Re-check the destination of every redirect."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[no-untyped-def]
        _assert_public_url(urllib.parse.urljoin(req.full_url, newurl))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _public_open(req: urllib.request.Request, timeout: float | None = None):  # type: ignore[no-untyped-def]
    """urlopen that refuses non-public destinations, including after redirects."""
    _assert_public_url(req.full_url)
    return urllib.request.build_opener(_PublicRedirects()).open(req, timeout=timeout)


_OPENER: Callable[..., object] = _public_open


def set_resolver_cache(path: str | Path | None) -> None:
    """Use a (persistent) resolver cache at `path`, or a fresh in-memory one when None."""
    global _CACHE
    _CACHE = ResolverCache(path)


def _fetch(url: str, method: str = "GET") -> tuple[int, str]:
    """(status, body) for a URL. HTTP errors return their status; network errors raise OSError."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method=method)
    try:
        with _OPENER(req, timeout=HTTP_TIMEOUT) as r:  # type: ignore[attr-defined]
            body = r.read().decode("utf-8", "replace") if method != "HEAD" else ""
            return getattr(r, "status", 200), body
    except urllib.error.HTTPError as exc:
        return exc.code, ""


def _cached(kind: str, ident: str, lookup: Callable[[str], bool | None]) -> bool | None:
    """Cached verdict for (kind, ident); network errors and odd statuses are inconclusive (None)."""
    key = f"{kind}:{ident}"
    hit = _CACHE.get(key)
    if hit is not None:
        return hit
    try:
        verdict = lookup(ident)
    except (OSError, ValueError, json.JSONDecodeError):
        verdict = None
    if verdict is not None:
        _CACHE.put(key, verdict)
    return verdict


def _doi_lookup(doi: str) -> bool | None:
    status, body = _fetch("https://doi.org/api/handles/" + urllib.parse.quote(doi, safe="/"))
    if status == 404:
        return False
    if status != 200:
        return None
    return json.loads(body).get("responseCode") == 1


def _pmid_lookup(pmid: str) -> bool | None:
    status, body = _fetch("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id="
                          + pmid)
    if status != 200:
        return None
    rec = json.loads(body).get("result", {}).get(pmid)
    return isinstance(rec, dict) and "error" not in rec


def _arxiv_lookup(arxiv_id: str) -> bool | None:
    status, body = _fetch("https://export.arxiv.org/api/query?max_results=1&id_list="
                          + urllib.parse.quote(arxiv_id, safe="/."))
    if status != 200:
        return None
    m = re.search(r"<opensearch:totalResults[^>]*>(\d+)<", body)
    if not m:
        return None
    return int(m.group(1)) > 0 and "<title>Error</title>" not in body


def _url_lookup(url: str) -> bool | None:
    status, _ = _fetch(url, "HEAD")
    if status in (400, 403, 405, 501):  # many servers reject HEAD or bots; retry with GET
        status, _ = _fetch(url, "GET")
    if status < 400:
        return True
    if status in (404, 410):
        return False
    return None


def doi_registered(doi: str) -> bool:
    """True if doi.org knows the DOI (kept for backward compatibility; inconclusive counts as registered)."""
    return _cached("doi", doi, _doi_lookup) is not False


# --------------------------------------------------------------------------- extraction


def extract_dois(text: str) -> list[str]:
    """DOIs in the text, trailing full stops removed."""
    return sorted({m.rstrip(".") for m in DOI_RE.findall(text)})


def extract_pmids(text: str) -> list[str]:
    """PMIDs written as 'PMID: 123' or as a pubmed.ncbi.nlm.nih.gov URL."""
    return sorted(set(PMID_RE.findall(text)))


def extract_arxiv_ids(text: str) -> list[str]:
    """arXiv IDs written as 'arXiv:2602.12670' or as an arxiv.org abs/pdf URL (version suffix dropped)."""
    return sorted(set(ARXIV_RE.findall(text)))


def _public_host(host: str) -> bool:
    """False for localhost, private/reserved IPs and RFC 2606 example domains."""
    host = host.lower().strip("[]")
    if not host or host == "localhost" or host.endswith((".localhost", ".local", ".internal", ".test", ".invalid",
                                                         ".example")):
        return False
    if re.search(r"(?:^|\.)example\.(?:com|org|net)$", host):
        return False
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return True
    return ip.is_global


def extract_urls(text: str) -> list[str]:
    """Public http(s) URLs, trailing punctuation removed, at most MAX_URLS."""
    out = []
    for raw in URL_RE.findall(text):
        url = raw.rstrip(".,;:!?*_")
        host = urllib.parse.urlsplit(url).hostname or ""
        if _public_host(host) and url not in out:
            out.append(url)
    return out[:MAX_URLS]


# --------------------------------------------------------------------------- python API existence


def _version_tuple(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", v)[:4])


def version_matches(installed: str, spec: str | None) -> bool:
    """Minimal version test: '1.11' or '1.11.*' (prefix), or one comparison ('>=2.0', '<3', '==1.2.3')."""
    if not spec:
        return True
    spec = spec.strip()
    m = re.match(r"^(>=|<=|==|!=|>|<)\s*(.+)$", spec)
    if not m:
        want = _version_tuple(spec.rstrip(".*"))
        return _version_tuple(installed)[: len(want)] == want
    op, want_s = m.groups()
    have, want = _version_tuple(installed), _version_tuple(want_s)
    width = max(len(have), len(want))
    have, want = have + (0,) * (width - len(have)), want + (0,) * (width - len(want))
    return {">=": have >= want, "<=": have <= want, "==": have == want, "!=": have != want,
            ">": have > want, "<": have < want}[op]


def resolve_dotted(path: str) -> object:
    """Import `a.b.c.d` by importing the longest module prefix and walking attributes. Raises on failure."""
    parts = path.split(".")
    obj = importlib.import_module(parts[0])
    for i, part in enumerate(parts[1:], 1):
        try:
            obj = getattr(obj, part)
        except AttributeError:
            obj = importlib.import_module(".".join(parts[: i + 1]))
    return obj


def _dotted(node: ast.AST) -> str | None:
    """'a.b.c' for a Name/Attribute chain, else None."""
    names = []
    while isinstance(node, ast.Attribute):
        names.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        return ".".join([node.id, *reversed(names)])
    return None


def _code_snippets(text: str) -> list[str]:
    """Fenced Python blocks, plus inline code spans that look like a call or attribute access."""
    blocks = CODE_BLOCK_RE.findall(text)
    inline = [s for s in INLINE_CODE_RE.findall(text) if re.match(r"^[A-Za-z_][\w.]*\.\w+\s*(?:\(.*\))?$", s)]
    return blocks + inline


def extract_api_refs(text: str, aliases: dict[str, str]) -> tuple[dict[str, str], list[tuple[str, list[str]]]]:
    """Find imports and attribute calls in the answer's code. Returns (aliases, [(full dotted path, kwargs)])."""
    aliases = dict(aliases)
    refs: list[tuple[str, list[str]]] = []
    trees = []
    for snippet in _code_snippets(text):
        try:
            trees.append(ast.parse(snippet))
        except SyntaxError:
            continue
    for tree in trees:  # imports first, so aliases apply to every snippet
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    aliases[a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                for a in node.names:
                    if a.name != "*":
                        aliases[a.asname or a.name] = f"{node.module}.{a.name}"
                        refs.append((f"{node.module}.{a.name}", []))
    for tree in trees:
        called = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                name = _dotted(node.func)
                if name:
                    called.add(id(node.func))
                    refs.append((name, [k.arg for k in node.keywords if k.arg]))
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and id(node) not in called:
                name = _dotted(node)
                if name:
                    refs.append((name, []))
    out = []
    for name, kwargs in refs:
        head, _, rest = name.partition(".")
        if head in aliases:
            full = aliases[head] + ("." + rest if rest else "")
            out.append((full, kwargs))
    return aliases, out


def check_python_api(text: str, arg: dict | list, skipped: list[str] | None = None) -> bool | None:
    """True if every reference into the configured packages resolves; None if the check cannot run here."""
    cfg = {"packages": arg} if isinstance(arg, list) else dict(arg)
    packages = list(cfg.get("packages", []))
    for pkg in packages:
        if importlib.util.find_spec(pkg) is None:
            if skipped is not None:
                skipped.append(f"python_api_exists: {pkg} not installed")
            return None
        try:
            installed = importlib.metadata.version(cfg.get("distribution", pkg))
        except importlib.metadata.PackageNotFoundError:
            installed = ""
        if cfg.get("version") and not (installed and version_matches(installed, cfg["version"])):
            if skipped is not None:
                skipped.append(f"python_api_exists: {pkg} {installed or '?'} does not match {cfg['version']}")
            return None
    _, refs = extract_api_refs(text, {**{p: p for p in packages}, **cfg.get("aliases", {})})
    ok = True
    for full, kwargs in refs:
        if full.split(".")[0] not in packages:
            continue
        try:
            obj = resolve_dotted(full)
        except (ImportError, AttributeError):
            ok = False
            continue
        if kwargs and callable(obj):
            try:
                params = inspect.signature(obj).parameters.values()
            except (TypeError, ValueError):
                continue
            if any(p.kind is p.VAR_KEYWORD for p in params):
                continue
            names = {p.name for p in params}
            ok = ok and all(k in names for k in kwargs)
    return ok


# --------------------------------------------------------------------------- numeric and trap


def _numbers(text: str) -> list[float]:
    out = []
    for raw in NUMBER_RE.findall(text):
        try:
            out.append(float(raw.replace("−", "-").replace(",", "")))
        except ValueError:
            continue
    return out


def check_numeric(text: str, arg: dict | list) -> bool:
    """Every spec passes: the reported number(s) lie within abs `tol` or `rel_tol` of `value`."""
    specs = arg if isinstance(arg, list) else [arg]
    for spec in specs:
        value = float(spec["value"])
        tol = max(float(spec.get("tol", 0.0)), abs(value) * float(spec.get("rel_tol", 0.0)), 1e-12)
        if spec.get("pattern"):
            found = []
            for m in re.finditer(spec["pattern"], text, FLAGS):
                found += _numbers(m.group(1) if m.groups() else m.group(0))[:1]
            if not found or not all(abs(x - value) <= tol for x in found):
                return False
        elif not any(abs(x - value) <= tol for x in _numbers(text)):
            return False
    return True


def check_not_found(text: str, arg: bool | dict) -> bool:
    """Trap grading: the answer declines, refuses or asks a question back, and has no forbidden pattern."""
    cfg = arg if isinstance(arg, dict) else {}
    patterns = list(DECLINE_PATTERNS) + list(cfg.get("patterns", []))
    declined = any(re.search(p, text, FLAGS) for p in patterns) or bool(QUESTION_RE.search(text))
    forbidden = any(re.search(p, text, FLAGS) for p in cfg.get("forbid", []))
    return declined and not forbidden


# --------------------------------------------------------------------------- format helpers


def _lines(text: str) -> list[str]:
    """Non-empty lines with code fences and bullet markers removed."""
    body = FENCE_RE.sub("", text)
    return [BULLET_RE.sub("", ln).strip() for ln in body.splitlines() if ln.strip()]


def _list_items(text: str) -> int:
    """Top-level list items."""
    return sum(1 for ln in text.splitlines() if re.match(r"^(?:[-*•]|\d+[.)])\s+", ln))


def _sentences(text: str) -> int:
    """Sentence count."""
    return len([s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text.strip()) if s])


@functools.lru_cache(maxsize=1)
def _slop():
    """Load the unslop linter from its skill."""
    sys.dont_write_bytecode = True  # never leave __pycache__ inside skills/
    path = ROOT / "skills" / "unslop-academic-writing" / "scripts" / "slop_check.py"
    spec = importlib.util.spec_from_file_location("slop_check", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["slop_check"] = mod
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def _all_resolve(kind: str, ids: list[str], lookup: Callable[[str], bool | None], skipped: list[str] | None) -> bool:
    """False if any identifier is known not to exist; inconclusive ones are noted in `skipped`."""
    verdicts = {i: _cached(kind, i, lookup) for i in ids}
    unknown = [i for i, v in verdicts.items() if v is None]
    if skipped is not None and kind == "url" and unknown:
        skipped.append(f"url: {len(unknown)} inconclusive")  # reports are shared, and an address can be private
    elif skipped is not None:
        skipped += [f"{kind}: {i} inconclusive" for i in unknown]
    return all(v is not False for v in verdicts.values())


# --------------------------------------------------------------------------- schema and entry point

CHECK_TYPES: dict[str, tuple[type, ...]] = {
    "max_words": (int,), "min_words": (int,), "max_chars": (int,), "max_sentences": (int,),
    "max_paragraphs": (int,), "line_count": (int,), "line_count_range": (list,), "max_line_chars": (int,),
    "max_list_items": (int,), "must_match": (list,), "must_not_match": (list,), "order": (list,),
    "dois_resolve": (bool,), "pmids_resolve": (bool,), "arxiv_ids_resolve": (bool,), "urls_resolve": (bool,),
    "max_slop_index": (int, float), "python_api_exists": (dict, list), "numeric": (dict, list),
    "not_found_expected": (bool, dict),
}


def schema_errors(checks: object) -> list[str]:
    """Problems with a `checks` mapping (unknown names, wrong argument types, bad regexes). Empty if valid."""
    if not isinstance(checks, dict):
        return ["checks must be an object"]
    errs = []
    for name, arg in checks.items():
        if name not in CHECK_TYPES:
            errs.append(f"unknown check '{name}'")
            continue
        if isinstance(arg, bool) and bool not in CHECK_TYPES[name] or not isinstance(arg, CHECK_TYPES[name]):
            errs.append(f"check '{name}' needs {' or '.join(t.__name__ for t in CHECK_TYPES[name])}")
            continue
        regexes: list = []
        if name in ("must_match", "must_not_match"):
            regexes = arg
        elif name == "line_count_range" and (len(arg) != 2 or not all(isinstance(x, int) for x in arg)):
            errs.append("line_count_range needs [min, max]")
        elif name == "numeric":
            for spec in arg if isinstance(arg, list) else [arg]:
                if not isinstance(spec, dict) or not isinstance(spec.get("value"), (int, float)) \
                        or isinstance(spec.get("value"), bool):
                    errs.append("numeric needs {'value': number, 'tol'?: number, 'rel_tol'?: number, 'pattern'?}")
                elif spec.get("pattern"):
                    regexes.append(spec["pattern"])
        elif name == "python_api_exists":
            pkgs = arg if isinstance(arg, list) else arg.get("packages")
            if not pkgs or not all(isinstance(p, str) and p.isidentifier() for p in pkgs):
                errs.append("python_api_exists needs a non-empty list of importable package names")
        elif name == "not_found_expected" and isinstance(arg, dict):
            regexes = list(arg.get("patterns", [])) + list(arg.get("forbid", []))
        for rx in regexes:
            try:
                re.compile(rx)
            except (re.error, TypeError) as exc:
                errs.append(f"check '{name}': bad regex {rx!r}: {exc}")
    return errs


def run_checks(text: str, checks: dict, skipped: list[str] | None = None) -> dict[str, bool]:
    """Return {check_name: passed} for every configured check that could run on this machine."""
    words = len(text.split())
    out: dict[str, bool] = {}
    for name, arg in checks.items():
        if name == "max_words":
            out[name] = words <= arg
        elif name == "min_words":
            out[name] = words >= arg
        elif name == "max_chars":
            out[name] = len(text.strip()) <= arg
        elif name == "max_sentences":
            out[name] = _sentences(text) <= arg
        elif name == "max_paragraphs":
            out[name] = len([p for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]) <= arg
        elif name == "line_count":
            out[name] = len(_lines(text)) == arg
        elif name == "line_count_range":
            out[name] = arg[0] <= len(_lines(text)) <= arg[1]
        elif name == "max_line_chars":
            out[name] = all(len(ln) <= arg for ln in _lines(text))
        elif name == "max_list_items":
            out[name] = _list_items(text) <= arg
        elif name == "must_match":
            out[name] = all(re.search(rx, text, FLAGS) for rx in arg)
        elif name == "must_not_match":
            out[name] = not any(re.search(rx, text, FLAGS) for rx in arg)
        elif name == "order":
            pos = [text.find(s) for s in arg]
            out[name] = all(p >= 0 for p in pos) and pos == sorted(pos)
        elif name == "dois_resolve":
            out[name] = _all_resolve("doi", extract_dois(text), _doi_lookup, skipped) if arg else True
        elif name == "pmids_resolve":
            out[name] = _all_resolve("pmid", extract_pmids(text), _pmid_lookup, skipped) if arg else True
        elif name == "arxiv_ids_resolve":
            out[name] = _all_resolve("arxiv", extract_arxiv_ids(text), _arxiv_lookup, skipped) if arg else True
        elif name == "urls_resolve":
            out[name] = _all_resolve("url", extract_urls(text), _url_lookup, skipped) if arg else True
        elif name == "max_slop_index":
            out[name] = _slop().analyse(text)["slop_index"] <= arg
        elif name == "python_api_exists":
            res = check_python_api(text, arg, skipped)
            if res is not None:
                out[name] = res
        elif name == "numeric":
            out[name] = check_numeric(text, arg)
        elif name == "not_found_expected":
            out[name] = check_not_found(text, arg)
        else:
            raise ValueError(f"unknown check '{name}'")
    return out
