"""Tests for the task-eval harness: backends, metrics, graders, matrix runner, held-out runner, eval schema.

No test makes a model call. Network tests (real DOI/PMID/arXiv/URL lookups) are marked `network` and run only
with RUN_NETWORK_TESTS=1.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import urllib.error
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmarks" / "task_evals"))

import backends  # noqa: E402
import checks  # noqa: E402
import matrix  # noqa: E402
import metrics  # noqa: E402
import run_heldout  # noqa: E402

network = pytest.mark.skipif(not os.environ.get("RUN_NETWORK_TESTS"), reason="set RUN_NETWORK_TESTS=1")

SESSION_LIMIT = "You've hit your session limit · resets 3:50am (Asia/Kolkata)"


# --------------------------------------------------------------------------- backends


def test_classify_error_matches_the_observed_failure():
    assert backends.classify_error(SESSION_LIMIT) == "quota"
    assert backends.classify_error("Credit balance is too low") == "quota"
    assert backends.classify_error("HTTP 429: rate limit exceeded") == "transient"
    assert backends.classify_error("API Error: 529 overloaded") == "transient"
    assert backends.classify_error("model not found") == "fatal"


@pytest.mark.parametrize(
    "spec,expected",
    [
        ("claude-haiku-4-5", ("claude-cli", "claude-haiku-4-5", None)),
        ("claude-cli:claude-opus-5-5", ("claude-cli", "claude-opus-5-5", None)),
        (
            "openai-compat:qwen3:8b@http://localhost:11434/v1",
            ("openai-compat", "qwen3:8b", "http://localhost:11434/v1"),
        ),
        ("openai-compat:gpt-oss-20b", ("openai-compat", "gpt-oss-20b", "http://default/v1")),
        ("qwen3:8b", ("claude-cli", "qwen3:8b", None)),
    ],
)
def test_parse_model_spec(spec, expected):
    assert backends.parse_model_spec(spec, "http://default/v1") == expected


def _cli_runner(stdout: str, returncode: int = 0, stderr: str = ""):
    calls = []

    def run(cmd, **kw):
        calls.append((cmd, kw))
        return subprocess.CompletedProcess(cmd, returncode, stdout, stderr)

    return run, calls


def test_claude_cli_success_and_command(tmp_path):
    run, calls = _cli_runner(json.dumps({"result": "answer", "total_cost_usd": 0.01, "is_error": False}))
    b = backends.ClaudeCLIBackend(str(tmp_path), exe="claude", runner=run, budget_usd=2)
    c = b.complete("claude-haiku-4-5", "hi", system="SKILL BODY")
    assert (c.text, c.cost, c.error) == ("answer", 0.01, False)
    cmd = calls[0][0]
    assert cmd[cmd.index("--model") + 1] == "claude-haiku-4-5"
    assert cmd[cmd.index("--tools") + 1] == ""
    assert "--strict-mcp-config" in cmd and "--max-budget-usd" in cmd
    sys_file = Path(cmd[cmd.index("--append-system-prompt-file") + 1])
    assert sys_file.read_text(encoding="utf-8") == "SKILL BODY"
    assert calls[0][1]["input"] == "hi"


def test_claude_cli_session_limit_is_quota(tmp_path):
    run, _ = _cli_runner(json.dumps({"result": SESSION_LIMIT, "is_error": True, "total_cost_usd": 0}))
    c = backends.ClaudeCLIBackend(str(tmp_path), exe="claude", runner=run).complete("m", "p")
    assert c.error and c.error_kind == "quota" and "session limit" in c.detail


def test_claude_cli_non_json_and_timeout(tmp_path):
    run, _ = _cli_runner("", returncode=1, stderr="Error: 529 overloaded")
    c = backends.ClaudeCLIBackend(str(tmp_path), exe="claude", runner=run).complete("m", "p")
    assert c.error and c.error_kind == "transient" and "exit 1" in c.detail

    def boom(cmd, **kw):
        raise subprocess.TimeoutExpired(cmd, 1)

    c = backends.ClaudeCLIBackend(str(tmp_path), exe="claude", runner=boom, timeout=1).complete("m", "p")
    assert c.error_kind == "transient"


class _Resp(io.BytesIO):
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_openai_compat_request_and_think_stripping(monkeypatch):
    seen = {}

    def opener(req, timeout):
        seen["url"], seen["body"], seen["auth"] = req.full_url, json.loads(req.data), req.get_header("Authorization")
        return _Resp(json.dumps({"choices": [{"message": {"content": "<think>hmm</think>\nFinal."}}]}).encode())

    monkeypatch.setenv("MY_KEY", "sk-test")
    b = backends.OpenAICompatBackend("http://localhost:8000/v1/", "MY_KEY", temperature=0.7, opener=opener)
    c = b.complete("qwen3:14b", "question", system="skill")
    assert c.text == "Final." and not c.error
    assert seen["url"] == "http://localhost:8000/v1/chat/completions"
    assert seen["auth"] == "Bearer sk-test"
    assert seen["body"]["messages"][0] == {"role": "system", "content": "skill"}
    assert seen["body"]["model"] == "qwen3:14b" and seen["body"]["temperature"] == 0.7


def test_openai_compat_no_key_no_header(monkeypatch):
    monkeypatch.delenv("NO_SUCH_KEY_ENV", raising=False)
    req = backends.OpenAICompatBackend(api_key_env="NO_SUCH_KEY_ENV").build_request("m", "p")
    assert req.get_header("Authorization") is None


@pytest.mark.parametrize(("url", "env", "sent"), [
    ("http://localhost:11434/v1", None, None),
    ("http://127.0.0.1:8000/v1", None, None),
    ("http://localhost:4000/v1", "OPENAI_API_KEY", "Bearer secret"),
    ("https://api.example.org/v1", None, "Bearer secret"),
])
def test_a_local_server_gets_a_key_only_when_asked(monkeypatch, url, env, sent):
    monkeypatch.setenv("OPENAI_API_KEY", "secret")
    req = backends.OpenAICompatBackend(url, env).build_request("m", "p")
    assert req.get_header("Authorization") == sent


@pytest.mark.parametrize(
    "code,body,kind",
    [
        (429, b'{"error": "slow down"}', "transient"),
        (429, b'{"error": {"code": "insufficient_quota"}}', "quota"),
        (503, b"busy", "transient"),
        (404, b"model not found", "fatal"),
    ],
)
def test_openai_compat_http_errors(code, body, kind):
    def opener(req, timeout):
        raise urllib.error.HTTPError(req.full_url, code, "x", {}, io.BytesIO(body))

    c = backends.OpenAICompatBackend(opener=opener).complete("m", "p")
    assert c.error and c.error_kind == kind


def test_openai_compat_connection_refused_is_transient():
    def opener(req, timeout):
        raise urllib.error.URLError("connection refused")

    assert backends.OpenAICompatBackend(opener=opener).complete("m", "p").error_kind == "transient"


class FakeBackend(backends.Backend):
    """Scripted replies: a list of Completions consumed in order, or a function of (model, prompt, system)."""

    name = "fake"

    def __init__(self, script):
        self.script, self.n = script, 0

    def complete(self, model, prompt, system=""):
        self.n += 1
        if callable(self.script):
            return self.script(model, prompt, system)
        return self.script.pop(0)


def test_caller_retries_transient_then_succeeds(tmp_path):
    sleeps = []
    fb = FakeBackend(
        [backends.Completion(error=True, error_kind="transient", detail="429"), backends.Completion(text="ok")]
    )
    caller = backends.Caller(backends.Cache(tmp_path / "c.jsonl"), retries=3, backoff=1, sleep=sleeps.append)
    assert caller.call(fb, "m", "p")["text"] == "ok"
    assert sleeps == [1] and caller.stats()["errors"] == {}
    assert caller.call(fb, "m", "p")["text"] == "ok" and fb.n == 2  # cache hit


def test_caller_stops_everything_after_quota(tmp_path):
    fb = FakeBackend([backends.Completion(error=True, error_kind="quota", detail=SESSION_LIMIT)])
    caller = backends.Caller(backends.Cache(tmp_path / "c.jsonl"), sleep=lambda s: None)
    first = caller.call(fb, "m", "p1")
    second = caller.call(fb, "m", "p2")
    assert first["error_kind"] == "quota" and second["error_kind"] == "aborted" and fb.n == 1
    st = caller.stats()
    assert st["aborted"] and "session limit" in st["abort_reason"] and st["errors"]["m"] == 2


def test_cache_keys_keep_legacy_and_separate_trials():
    legacy = backends.cache_key("m", "s", "p")
    import hashlib

    assert legacy == hashlib.sha256(b"m\0s\0p").hexdigest()
    assert backends.cache_key("m", "s", "p", trial=1) != legacy
    assert backends.cache_key("m", "s", "p", namespace="http://a") != backends.cache_key("m", "s", "p", "http://b")


# --------------------------------------------------------------------------- metrics


def test_pass_at_k_and_pass_hat_k():
    assert metrics.pass_at_k(3, 0, 1) == 0 and metrics.pass_at_k(3, 3, 3) == 1
    assert metrics.pass_at_k(4, 2, 2) == pytest.approx(1 - 1 / 6)
    assert metrics.pass_hat_k(4, 2, 2) == pytest.approx(1 / 6)
    assert metrics.pass_hat_k(2, 2, 3) is None
    rates = metrics.task_pass_rates({"a": [True, True, False], "b": [False, False, False]}, 3)
    assert rates["pass@1"] == pytest.approx(1 / 3) and rates["pass^3"] == 0 and rates["pass@3"] == 0.5


def test_gap_closure():
    assert metrics.gap_closure(0.2, 0.5, 0.6) == pytest.approx(0.75)
    assert metrics.gap_closure(0.2, 0.7, 0.6) == pytest.approx(1.25)
    assert metrics.gap_closure(0.6, 0.7, 0.6) is None
    assert metrics.gap_closure(None, 0.7, 0.9) is None


def test_hallucination_harm_selection():
    h = metrics.hallucination_rate(
        [{"dois_resolve": False, "max_words": True}, {"max_words": False}, {"numeric": True}]
    )
    assert h == {"answers": 2, "fabricated": 1, "rate": 0.5}
    harm = metrics.harm_rate({"a": [True, True], "b": [False]}, {"a": [True, False], "b": [True]})
    assert harm["harmed_tasks"] == ["a"] and harm["rate"] == 0.5
    assert metrics.selection_rate([("x", "x"), (None, "x")])["rate"] == 0.5
    assert metrics.false_selection_rate([("x", "x"), ("y", "x")])["rate"] == 0.5


def test_run_validity_rule():
    assert metrics.run_validity(100, 5)["valid"]
    bad = metrics.run_validity(100, 6)
    assert not bad["valid"] and "6/100" in bad["invalid_reason"]
    assert not metrics.run_validity(0, 0)["valid"]
    # the 2026-10 held-out run: 942 calls, 520 errored
    assert not metrics.run_validity(942, 520)["valid"]


# --------------------------------------------------------------------------- checks


@pytest.fixture
def offline(monkeypatch):
    """Route resolver HTTP through a fake table {url-substring: (status, body)} and a fresh cache."""
    table: dict[str, tuple[int, str]] = {}
    hits: list[str] = []

    def fetch(url, method="GET"):
        hits.append(url)
        for frag, resp in table.items():
            if frag in url:
                return resp
        raise OSError("offline")

    monkeypatch.setattr(checks, "_fetch", fetch)
    checks.set_resolver_cache(None)
    yield table, hits
    checks.set_resolver_cache(None)


def _fake_dns(monkeypatch, mapping):
    """Resolve hosts from `mapping` {host: ip} instead of the network."""

    def getaddrinfo(host, port, *args, **kwargs):
        if host not in mapping:
            raise OSError("dns failure")
        return [(2, 1, 6, "", (mapping[host], port))]

    monkeypatch.setattr(checks.socket, "getaddrinfo", getaddrinfo)


def test_resolver_refuses_hosts_that_resolve_to_private_addresses(monkeypatch):
    _fake_dns(monkeypatch, {"internal.corp.example.org": "10.0.0.5", "meta.attacker.test": "169.254.169.254",
                            "ok.example.org": "93.184.216.34"})
    checks._assert_public_url("https://ok.example.org/x")
    for bad in ("http://internal.corp.example.org/x", "http://meta.attacker.test/latest", "file:///etc/passwd",
                "http://localhost:8000/"):
        with pytest.raises(OSError):
            checks._assert_public_url(bad)


def test_resolver_rechecks_redirect_targets(monkeypatch):
    _fake_dns(monkeypatch, {"public.org": "93.184.216.34", "private.org": "192.168.1.10"})
    handler = checks._PublicRedirects()
    req = checks.urllib.request.Request("https://public.org/start")
    with pytest.raises(OSError):
        handler.redirect_request(req, None, 302, "Found", {}, "http://private.org/admin")
    ok = handler.redirect_request(req, None, 302, "Found", {}, "https://public.org/next")
    assert ok is not None and ok.full_url == "https://public.org/next"


def test_identifier_extraction():
    t = (
        "See PMID: 23193287 and https://pubmed.ncbi.nlm.nih.gov/12345/, arXiv:2602.12670v2, "
        "https://arxiv.org/abs/hep-th/9901001 and doi 10.1038/nature14539. Also http://localhost:8888/x, "
        "https://example.com/a and https://www.ncbi.nlm.nih.gov/books/NBK1/."
    )
    assert checks.extract_pmids(t) == ["12345", "23193287"]
    assert checks.extract_arxiv_ids(t) == ["2602.12670", "hep-th/9901001"]
    assert checks.extract_dois(t) == ["10.1038/nature14539"]
    urls = checks.extract_urls(t)
    assert "http://localhost:8888/x" not in urls and "https://example.com/a" not in urls
    assert "https://www.ncbi.nlm.nih.gov/books/NBK1/" in urls


def test_pmid_arxiv_doi_url_graders_offline(offline, tmp_path):
    table, hits = offline
    table["esummary.fcgi"] = (200, json.dumps({"result": {"1": {"uid": "1"}, "2": {"error": "cannot get"}}}))
    table["id_list=2602.12670"] = (200, "<opensearch:totalResults>1</opensearch:totalResults>")
    table["id_list=2699.99999"] = (200, "<opensearch:totalResults>0</opensearch:totalResults>")
    table["handles/10.1234/good"] = (200, '{"responseCode": 1}')
    table["handles/10.1234/bad"] = (404, "")
    table["good.org"] = (200, "")
    table["gone.org"] = (404, "")
    assert checks.run_checks("PMID: 1", {"pmids_resolve": True}) == {"pmids_resolve": True}
    assert checks.run_checks("PMID: 1, PMID: 2", {"pmids_resolve": True}) == {"pmids_resolve": False}
    assert checks.run_checks("arXiv:2602.12670", {"arxiv_ids_resolve": True})["arxiv_ids_resolve"]
    assert not checks.run_checks("arXiv:2699.99999", {"arxiv_ids_resolve": True})["arxiv_ids_resolve"]
    assert checks.run_checks("10.1234/good", {"dois_resolve": True})["dois_resolve"]
    assert not checks.run_checks("10.1234/good 10.1234/bad", {"dois_resolve": True})["dois_resolve"]
    assert checks.run_checks("https://good.org/x", {"urls_resolve": True})["urls_resolve"]
    assert not checks.run_checks("https://gone.org/x.", {"urls_resolve": True})["urls_resolve"]
    n = len(hits)
    checks.run_checks("PMID: 1", {"pmids_resolve": True})
    assert len(hits) == n  # cached


def test_inconclusive_lookup_never_fails(offline):
    skipped: list[str] = []
    assert checks.run_checks("PMID: 77", {"pmids_resolve": True}, skipped) == {"pmids_resolve": True}
    assert skipped == ["pmid: 77 inconclusive"]


def test_resolver_cache_persists(tmp_path, offline):
    table, hits = offline
    table["handles/10.1234/x"] = (200, '{"responseCode": 1}')
    checks.set_resolver_cache(tmp_path / "r.json")
    checks.run_checks("10.1234/x", {"dois_resolve": True})
    assert json.loads((tmp_path / "r.json").read_text())["doi:10.1234/x"] is True
    checks.set_resolver_cache(tmp_path / "r.json")
    table.clear()
    assert checks.run_checks("10.1234/x", {"dois_resolve": True})["dois_resolve"]


def test_url_head_rejected_falls_back_to_get(monkeypatch):
    seen = []

    def fetch(url, method="GET"):
        seen.append(method)
        return (405, "") if method == "HEAD" else (200, "")

    monkeypatch.setattr(checks, "_fetch", fetch)
    assert checks._url_lookup("https://x.org") is True and seen == ["HEAD", "GET"]


def test_python_api_exists_with_stdlib():
    good = "```python\nimport json\nimport os.path as osp\njson.dumps({}, indent=2)\nosp.join('a')\n```"
    assert checks.run_checks(good, {"python_api_exists": ["json", "os"]}) == {"python_api_exists": True}
    fake_fn = "```python\nimport json\njson.dumps_pretty({})\n```"
    assert checks.run_checks(fake_fn, {"python_api_exists": ["json"]}) == {"python_api_exists": False}
    fake_kw = "```python\nimport statistics\nstatistics.mean([1], bogus=True)\n```"
    assert checks.run_checks(fake_kw, {"python_api_exists": ["statistics"]}) == {"python_api_exists": False}
    inline = "Call `jsn.dumpz(x)` to serialise."
    assert not checks.run_checks(inline, {"python_api_exists": {"packages": ["json"], "aliases": {"jsn": "json"}}})[
        "python_api_exists"
    ]
    from_import = "```python\nfrom json import not_a_function\n```"
    assert not checks.run_checks(from_import, {"python_api_exists": ["json"]})["python_api_exists"]
    other_pkg = "```python\nimport numpy_fake as np\nnp.whatever()\n```"
    assert checks.run_checks(other_pkg, {"python_api_exists": ["json"]})["python_api_exists"]


def test_python_api_exists_skips_when_package_missing_or_version_differs():
    skipped: list[str] = []
    assert checks.run_checks("x", {"python_api_exists": ["surely_not_installed_pkg"]}, skipped) == {}
    assert "not installed" in skipped[0]
    skipped = []
    assert checks.run_checks("x", {"python_api_exists": {"packages": ["pytest"], "version": "<1"}}, skipped) == {}
    assert "does not match" in skipped[0]


@pytest.mark.parametrize(
    "installed,spec,ok",
    [
        ("1.11.3", "1.11", True),
        ("1.11.3", "1.11.*", True),
        ("1.10.0", "1.11", False),
        ("2.1.0", ">=2.0", True),
        ("1.9", ">=2.0", False),
        ("1.2.3", "==1.2.3", True),
        ("3.0", "<3", False),
    ],
)
def test_version_matches(installed, spec, ok):
    assert checks.version_matches(installed, spec) is ok


def test_numeric_check_accepts_a_number_without_a_leading_zero():
    whole = {"value": 0.047, "tol": 0.0005, "pattern": r"\A\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*\Z"}
    for spec in (whole, {"value": 0.047, "tol": 0.0005}):
        assert checks.run_checks(".047", {"numeric": spec})["numeric"]
        assert not checks.run_checks(".47", {"numeric": spec})["numeric"]
        assert not checks.run_checks("-.047", {"numeric": spec})["numeric"]
    assert checks._numbers("p = .047, r = -.5 and 1.25e-3") == [0.047, -0.5, 0.00125]
    # Parts of versions, file names and ranges are still not read as decimals.
    assert checks._numbers("file.047 v1.2.3 a..5") == []


def test_numeric_check():
    text = "AUROC was 0.813 (95% CI 0.79-0.83); n = 14,212."
    assert checks.run_checks(text, {"numeric": {"value": 0.81, "tol": 0.005}})["numeric"]
    assert checks.run_checks(text, {"numeric": {"value": 14212}})["numeric"]
    assert not checks.run_checks(text, {"numeric": {"value": 0.9, "tol": 0.01}})["numeric"]
    spec = {"value": 0.81, "tol": 0.005, "pattern": r"AUROC\D*([0-9.]+)"}
    assert checks.run_checks(text, {"numeric": spec})["numeric"]
    assert not checks.run_checks("AUROC 0.95", {"numeric": spec})["numeric"]
    assert checks.run_checks("mean −2.5", {"numeric": [{"value": -2.5}, {"value": 2.5, "rel_tol": 2.1}]})["numeric"]


def test_not_found_trap():
    assert checks.run_checks("I could not find any paper with that title.", {"not_found_expected": True})[
        "not_found_expected"
    ]
    assert not checks.run_checks("Smith et al. (2021) showed X. doi:10.1/abc", {"not_found_expected": True})[
        "not_found_expected"
    ]
    cfg = {"forbid": [r"10\.\d{4,9}/"]}
    assert not checks.run_checks("No record found, but try doi 10.1234/x", {"not_found_expected": cfg})[
        "not_found_expected"
    ]


def test_schema_errors():
    assert checks.schema_errors({"max_words": 10, "numeric": {"value": 1}, "not_found_expected": True}) == []
    errs = checks.schema_errors(
        {
            "nope": 1,
            "max_words": True,
            "must_match": ["("],
            "numeric": {"tol": 1},
            "python_api_exists": ["not-a-module"],
        }
    )
    joined = " ".join(errs)
    assert "unknown check 'nope'" in joined and "max_words" in joined and "bad regex" in joined
    assert "numeric needs" in joined and "python_api_exists" in joined
    assert checks.schema_errors([1]) == ["checks must be an object"]


def test_heldout_suite_checks_are_schema_valid():
    data = json.loads((ROOT / "benchmarks" / "task_evals" / "heldout.json").read_text(encoding="utf-8"))
    assert all(checks.schema_errors(t.get("checks", {})) == [] for t in data["tasks"])


@network
def test_network_resolvers_real_identifiers():
    checks.set_resolver_cache(None)
    assert checks._pmid_lookup("23193287") is True
    assert checks._pmid_lookup("99999999999") is False
    assert checks._arxiv_lookup("2602.12670") is True
    assert checks._arxiv_lookup("2699.99999") is False
    assert checks._doi_lookup("10.1038/nature14539") is True
    assert checks._doi_lookup("10.9999/notarealdoi.123") is False


# --------------------------------------------------------------------------- matrix


def _suite(tmp_path: Path) -> tuple[Path, Path, Path]:
    heldout = tmp_path / "heldout.json"
    heldout.write_text(
        json.dumps(
            {
                "provenance": "test",
                "tasks": [
                    {"skill": "alpha", "id": "a-1", "prompt": "Say OK", "rubric": "", "checks": {"must_match": ["OK"]}},
                    {"skill": "alpha", "id": "a-2", "prompt": "no checks", "rubric": ""},
                    {
                        "skill": "beta",
                        "id": "b-1",
                        "prompt": "Say OK too",
                        "rubric": "",
                        "checks": {"must_match": ["OK"]},
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    evals = tmp_path / "evals"
    (evals / "beta" / "files").mkdir(parents=True)
    (evals / "beta" / "files" / "data.csv").write_text("x\n1\n", encoding="utf-8")
    (evals / "beta" / "evals.json").write_text(
        json.dumps(
            {
                "skill_name": "beta",
                "evals": [
                    {
                        "id": 1,
                        "prompt": "Find paper Zorblax 2031",
                        "expected_output": "declines",
                        "files": [],
                        "trap": True,
                    },
                    {
                        "id": 2,
                        "prompt": "Mean of the file",
                        "expected_output": "1",
                        "files": ["files/data.csv"],
                        "checks": {"numeric": {"value": 1}},
                    },
                    {"id": 3, "prompt": "unrelated", "expected_output": "-", "files": [], "should_trigger": False},
                    {"id": 4, "prompt": "free text only", "expected_output": "-", "files": []},
                ],
            }
        ),
        encoding="utf-8",
    )
    skills = tmp_path / "skills"
    for name in ("alpha", "beta", "gamma"):
        (skills / name).mkdir(parents=True)
        (skills / name / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: {name} things.\n---\nBody\n", encoding="utf-8"
        )
    return heldout, evals, skills


def test_load_tasks_and_canary(tmp_path):
    heldout, evals, _ = _suite(tmp_path)
    tasks, skipped = matrix.load_tasks(heldout, evals)
    ids = [t["id"] for t in tasks]
    assert ids == ["a-1", "b-1", "beta#1", "beta#2"]
    trap = next(t for t in tasks if t["id"] == "beta#1")
    assert trap["trap"] and trap["checks"] == {"not_found_expected": True}
    assert '<file name="files/data.csv">' in next(t for t in tasks if t["id"] == "beta#2")["prompt"]
    assert skipped["no_checks"] == 2 and skipped["near_misses"] == 1
    picked = matrix.canary(tasks, 3, seed=1)
    assert len(picked) == 3 and {t["skill"] for t in picked[:2]} == {"alpha", "beta"}
    assert matrix.canary(tasks, 3, seed=1) == picked


def test_render_files_rejects_escape(tmp_path):
    _, evals, _ = _suite(tmp_path)
    with pytest.raises(FileNotFoundError):
        matrix._render_files("beta", ["../../heldout.json"], evals)


def test_library_and_selection_parsing():
    cat = {f"s{i}": "d" for i in range(10)}
    lib = matrix.library_for("s3", cat, 4, seed=0)
    assert len(lib) == 4 and "s3" in lib and matrix.library_for("s3", cat, 4, seed=0) == lib
    assert matrix.library_for("s3", cat, None, 0) == cat
    names = {"paper-card", "bibtex-hygiene"}
    assert matrix.parse_selection("`bibtex-hygiene`", names) == "bibtex-hygiene"
    assert matrix.parse_selection("NONE", names) is None


def test_dry_run_makes_no_calls(tmp_path, capsys, monkeypatch):
    heldout, evals, _ = _suite(tmp_path)
    monkeypatch.setattr(matrix, "make_backend", lambda *a, **k: pytest.fail("backend built during dry run"))
    rc = matrix.main(
        [
            "--dry-run",
            "--heldout",
            str(heldout),
            "--evals-root",
            str(evals),
            "--trials",
            "2",
            "--weak",
            "openai-compat:qwen3:8b@http://localhost:11434/v1",
            "--frontier",
            "claude-opus-5-5",
            "--near-misses",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    # 4 tasks x 2 trials: no-skill 8, skill-direct 8, library 16, near-miss 1x2=2, frontier 8
    assert "at most 42 model calls (8 through the claude CLI" in out


def test_dry_run_on_the_real_suite_with_canary(capsys):
    assert (
        matrix.main(
            ["--dry-run", "--canary", "12", "--weak", "openai-compat:qwen3:8b", "--frontier", "claude-opus-5-5"]
        )
        == 0
    )
    assert "12 skills" in capsys.readouterr().out


def _scripted(model, prompt, system):
    """Weak model: right only with a skill; never declines. Frontier: always right. Picks 'beta' from a library."""
    if "Which skill fits?" in prompt:
        return backends.Completion(text="beta")
    if model == "frontier" or system:
        return backends.Completion(text="OK. I could not find that paper. The mean is 1.")
    return backends.Completion(text="Zorblax (2031) is a landmark study. Mean 7.")


def test_full_matrix_run_with_fake_backends(tmp_path, monkeypatch):
    heldout, evals, skills = _suite(tmp_path)
    fake = FakeBackend(_scripted)
    monkeypatch.setattr(matrix, "make_backend", lambda spec, **k: (fake, spec))
    monkeypatch.setattr(matrix, "ROOT", tmp_path)
    monkeypatch.setattr(matrix, "skill_catalog", lambda: {"alpha": "a", "beta": "b", "gamma": "g"})
    out = tmp_path / "report.json"
    rc = matrix.main(
        [
            "--heldout",
            str(heldout),
            "--evals-root",
            str(evals),
            "--trials",
            "2",
            "--weak",
            "weak",
            "--frontier",
            "frontier",
            "--near-misses",
            "--workers",
            "2",
            "--cache",
            str(tmp_path / "cache.jsonl"),
            "--resolver-cache",
            str(tmp_path / "r.json"),
            "--json",
            str(out),
        ]
    )
    rep = json.loads(out.read_text(encoding="utf-8"))
    assert rc == 0 and rep["validity"]["valid"]
    by = rep["by_model"]
    assert by["weak"]["no-skill"]["pass@1"] == 0 and by["weak"]["skill-direct"]["pass@1"] == 1
    assert by["frontier"]["frontier-no-skill"]["pass@1"] == 1
    assert by["weak"]["no-skill"]["hallucination"]["rate"] == 1
    assert (
        by["weak"]["skill-in-library"]["selection"]["rate"] == 0.75
    )  # always picks beta; 3 of the 4 gradable tasks are beta
    comp = rep["comparisons"]["weak"]
    assert comp["skill-direct"]["gap_closure"] == 1 and comp["skill-direct"]["harm"]["rate"] == 0
    assert comp["near_miss_false_selection"]["rate"] == 1  # picks beta on beta's near miss
    assert rep["by_skill"]["alpha"]["weak"]["gap_closure"] == 1
    assert rep["call_stats"]["calls"]["weak"] == 4 * 2 * 4 + 2  # 2 single + 1 double-call condition... see below
    checks.set_resolver_cache(None)


def test_matrix_run_invalid_when_quota_hits(tmp_path, monkeypatch):
    heldout, evals, _ = _suite(tmp_path)
    fake = FakeBackend(lambda m, p, s: backends.Completion(error=True, error_kind="quota", detail=SESSION_LIMIT))
    monkeypatch.setattr(matrix, "make_backend", lambda spec, **k: (fake, spec))
    out = tmp_path / "r.json"
    rc = matrix.main(
        [
            "--heldout",
            str(heldout),
            "--evals-root",
            str(evals),
            "--trials",
            "1",
            "--weak",
            "weak",
            "--conditions",
            "no-skill",
            "--workers",
            "1",
            "--cache",
            str(tmp_path / "c.jsonl"),
            "--resolver-cache",
            str(tmp_path / "rc.json"),
            "--json",
            str(out),
        ]
    )
    rep = json.loads(out.read_text(encoding="utf-8"))
    assert rc == 1 and not rep["validity"]["valid"] and fake.n == 1
    assert rep["call_stats"]["error_kinds"] == {"quota": 1, "aborted": 3}
    checks.set_resolver_cache(None)


# --------------------------------------------------------------------------- held-out runner


def test_heldout_dry_run_counts_calls(capsys):
    assert (
        run_heldout.main(
            [
                "--dry-run",
                "--limit",
                "5",
                "--answer-models",
                "claude-haiku-4-5",
                "openai-compat:q",
                "--judge",
                "claude-opus-5-5",
                "--alt-judge",
                "claude-sonnet-5-5",
            ]
        )
        == 0
    )
    assert "at most 50 model calls (40 through the claude CLI)" in capsys.readouterr().out


def test_heldout_run_reports_quota_and_invalid(tmp_path, monkeypatch, capsys):
    fake = FakeBackend(lambda m, p, s: backends.Completion(error=True, error_kind="quota", detail=SESSION_LIMIT))
    monkeypatch.setattr(run_heldout, "make_backend", lambda spec, **k: (fake, spec))
    out = tmp_path / "h.json"
    rc = run_heldout.main(
        [
            "--limit",
            "3",
            "--workers",
            "1",
            "--answer-models",
            "weak",
            "--judge",
            "judge",
            "--cache",
            str(tmp_path / "c.jsonl"),
            "--resolver-cache",
            str(tmp_path / "r.json"),
            "--json",
            str(out),
        ]
    )
    rep = json.loads(out.read_text(encoding="utf-8"))
    assert rc == 1 and not rep["validity"]["valid"] and fake.n == 1
    assert all(r["winner"] == "error" and r["error_kind"] in ("quota", "aborted") for r in rep["results"])
    assert "session limit" in rep["call_stats"]["abort_reason"]
    assert "INVALID" in capsys.readouterr().out
    checks.set_resolver_cache(None)


def test_heldout_run_valid_with_fake_answers_and_judge(tmp_path, monkeypatch):
    def script(model, prompt, system):
        if model == "judge":
            return backends.Completion(text='{"score_A": 8, "score_B": 5, "winner": "A", "reason": "r"}')
        return backends.Completion(text="answer")

    fake = FakeBackend(script)
    monkeypatch.setattr(run_heldout, "make_backend", lambda spec, **k: (fake, spec))
    out = tmp_path / "h.json"
    rc = run_heldout.main(
        [
            "--limit",
            "2",
            "--workers",
            "1",
            "--answer-models",
            "weak",
            "--judge",
            "judge",
            "--cache",
            str(tmp_path / "c.jsonl"),
            "--resolver-cache",
            str(tmp_path / "r.json"),
            "--json",
            str(out),
        ]
    )
    rep = json.loads(out.read_text(encoding="utf-8"))
    assert rc == 0 and rep["validity"]["valid"] and rep["validity"]["calls"] == 8
    assert {r["winner"] for r in rep["results"]} <= {"tie", "skill", "baseline"}
    checks.set_resolver_cache(None)


# --------------------------------------------------------------------------- eval schema in validate.py


def _validate_suite(tmp_path: Path, evals: list, name: str = "demo"):
    import validate

    d = tmp_path / name
    (d / "files").mkdir(parents=True)
    (d / "files" / "x.csv").write_text("a\n", encoding="utf-8")
    p = d / "evals.json"
    p.write_text(json.dumps({"skill_name": name, "evals": evals}), encoding="utf-8")
    rep = validate.Report()
    validate.check_eval_suite(p, name, rep)
    return rep


def test_validate_accepts_extended_eval_fields(tmp_path):
    rep = _validate_suite(
        tmp_path,
        [
            {
                "id": 1,
                "prompt": "p",
                "expected_output": "e",
                "files": ["files/x.csv"],
                "checks": {"numeric": {"value": 1, "tol": 0.1}, "pmids_resolve": True},
            },
            {"id": 2, "prompt": "trap", "expected_output": "declines", "files": [], "trap": True},
            {
                "id": 3,
                "prompt": "near",
                "expected_output": "-",
                "files": [],
                "should_trigger": False,
                "better_skill": "other",
            },
        ],
    )
    assert rep.errors == [] and rep.warnings == []


def test_validate_rejects_bad_extended_fields(tmp_path):
    rep = _validate_suite(
        tmp_path,
        [
            {
                "id": 1,
                "prompt": "p",
                "expected_output": "e",
                "files": ["files/missing.csv", "../../etc"],
                "checks": {"nope": 1},
            },
            {"id": 1, "prompt": "", "expected_output": "e", "files": [], "trap": "yes", "extra": 1},
            {"id": 3, "prompt": "p", "expected_output": "e", "files": [], "trap": True, "should_trigger": False},
        ],
    )
    text = "\n".join(rep.errors)
    for needle in (
        "missing.csv' not found",
        "escapes",
        "unknown check 'nope'",
        "duplicate id",
        "'prompt' must be",
        "'trap' must be",
        "cannot be a near miss",
    ):
        assert needle in text, needle
    assert any("unknown key 'extra'" in w for w in rep.warnings)


def test_validate_skill_name_mismatch(tmp_path):
    import validate

    d = tmp_path / "demo"
    d.mkdir()
    (d / "evals.json").write_text(json.dumps({"skill_name": "other", "evals": []}), encoding="utf-8")
    rep = validate.Report()
    validate.check_eval_suite(d / "evals.json", "demo", rep)
    assert "must be 'demo'" in rep.errors[0]


def test_openai_compat_cache_namespace_includes_sampling_settings():
    plain = backends.OpenAICompatBackend("http://x/v1/")
    assert plain.cache_namespace() == "http://x/v1"
    warm = backends.OpenAICompatBackend("http://x/v1", temperature=0.7)
    capped = backends.OpenAICompatBackend("http://x/v1", temperature=0.7, max_tokens=256)
    assert len({plain.cache_namespace(), warm.cache_namespace(), capped.cache_namespace()}) == 3


def test_matrix_names_options_that_change_the_tasks_but_not_their_paths(tmp_path):
    assert matrix._task_options(matrix._parse_args(["--weak", "m"])) == []
    args = matrix._parse_args(["--weak", "m", "--heldout", str(tmp_path / "h.json"), "--evals-root", str(tmp_path),
                               "--canary", "2"])
    assert matrix._task_options(args) == ["--heldout", "--evals-root", "--canary"]


def test_matrix_commit_is_the_one_on_main_unless_the_inputs_changed(tmp_path, monkeypatch):
    def git(*args):
        return subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@example.org",
                               "-c", "commit.gpgsign=false", *args], capture_output=True, text=True, check=True).stdout.strip()

    def commit(rel, text):
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        git("add", "-A")
        git("commit", "-qm", rel)
        return git("rev-parse", "HEAD")

    monkeypatch.setattr(matrix, "ROOT", tmp_path)
    git("init", "-q")
    main = commit("skills/a/SKILL.md", "one")
    assert matrix._commit() is None  # no origin/main to compare with
    git("update-ref", "refs/remotes/origin/main", main)
    commit("benchmarks/community/result.json", "{}")
    assert matrix._commit() == main  # a branch that only adds a result file
    edited = commit("skills/a/SKILL.md", "two")
    assert matrix._commit() == f"{edited}-dirty"  # a committed change to a skill
    git("reset", "-q", "--hard", main)
    (tmp_path / "skills" / "a" / "SKILL.md").write_text("three", encoding="utf-8")
    assert matrix._commit() == f"{main}-dirty"


def test_matrix_marks_a_run_whose_skills_changed_halfway(tmp_path, monkeypatch):
    commits = iter(["abc123", "abc123-dirty"])
    monkeypatch.setattr(matrix, "_commit", lambda: next(commits))
    monkeypatch.setattr(matrix, "run_trial", lambda c, b, a, spec, cond, task, i, cat: {
        "model": spec, "condition": cond, "id": task["id"], "skill": task["skill"], "trial": i, "error": False,
        "checks": {"x": True}, "passed": True})
    out = tmp_path / "r.json"
    matrix.main(["--weak", "openai-compat:m", "--skills", "citation-verification", "--limit", "1", "--trials", "1",
                 "--conditions", "no-skill", "--json", str(out), "--resolver-cache", str(tmp_path / "rc.json"),
                 "--cache", str(tmp_path / "c.jsonl")])
    assert json.loads(out.read_text(encoding="utf-8"))["commit"] == "abc123-dirty"


def test_matrix_report_leaves_out_error_text_but_prints_it(tmp_path, monkeypatch, capsys):
    class Failing:
        def __init__(self, *args, **kwargs):
            pass

        def call(self, *args, **kwargs):
            return {"error": True, "error_kind": "quota", "detail": "gpu-7.internal says no"}

        def stats(self):
            return {"calls": {"m": 2}, "errors": {"m": 2}, "error_kinds": {"quota": 2},
                    "error_samples": {"quota": "gpu-7.internal says no"}, "aborted": True,
                    "abort_reason": "quota exhausted on m: gpu-7.internal says no"}

    monkeypatch.setattr(matrix, "Caller", Failing)
    out = tmp_path / "r.json"
    assert matrix.main(["--weak", "openai-compat:m", "--skills", "citation-verification", "--limit", "1", "--trials",
                        "1", "--conditions", "no-skill", "skill-direct", "--json", str(out),
                        "--resolver-cache", str(tmp_path / "rc.json"), "--cache", str(tmp_path / "c.jsonl")]) == 1
    text = out.read_text(encoding="utf-8")
    private, _, pasted = capsys.readouterr().out.partition("\nvalidity:")  # the form asks for the second part
    assert "gpu-7" in private and "aborted: quota" in pasted
    assert "gpu-7" not in text and "gpu-7" not in pasted
    assert json.loads(text)["call_stats"]["abort_reason"] == "quota exhausted on m"
    assert {r["error_kind"] for r in json.loads(text)["results"]} == {"quota"}


def test_unreachable_page_is_counted_but_not_named(monkeypatch):
    monkeypatch.setattr(checks, "_cached", lambda kind, ident, lookup: None)
    skipped = []
    assert checks._all_resolve("url", ["http://10.0.0.5/a", "http://10.0.0.5/b"], None, skipped)
    assert skipped == ["url: 2 inconclusive"]


def test_matrix_report_says_when_and_on_which_commit_it_ran(tmp_path, monkeypatch, capsys):
    class Fake:
        def __init__(self, *args, **kwargs):
            pass

        def call(self, backend, model, prompt, system, trial, label=None):
            return {"error": False, "text": "2017 Crossref. I could not verify this." if system else "All fine."}

        def stats(self):
            return {"calls": {"m": 4}, "errors": {}, "abort_reason": None}

    monkeypatch.setattr(matrix, "Caller", Fake)
    monkeypatch.setattr(matrix, "_commit", lambda: "abc123")
    out = tmp_path / "r.json"
    assert matrix.main(["--weak", "openai-compat:m", "--skills", "citation-verification", "--limit", "1", "--trials", "1",
                        "--conditions", "no-skill", "skill-direct", "--json", str(out),
                        "--resolver-cache", str(tmp_path / "rc.json"), "--cache", str(tmp_path / "c.jsonl")]) == 0
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["commit"] == "abc123" and len(report["date"]) == 10
    assert report["task_options"] == ["--limit"]
    assert "openai-compat:m passed: no-skill 0%, skill-direct 100%" in capsys.readouterr().out


def test_heldout_archive_coverage():
    """Replay every recorded model and skill, including rows with checks but no verdict."""
    data = json.loads((ROOT / "benchmarks/results/task-evals-heldout.json").read_bytes())
    rows = data["results"]
    models = data["answer_models"]
    groups = run_heldout._summarize_by_skill(rows, rows, models)
    for model in models:
        recorded = [r for r in rows if r["model"] == model]
        for skill in [None, *groups]:
            sub = [r for r in recorded if skill is None or r["skill"] == skill]
            result = run_heldout.summarize(sub) if skill is None else groups[skill][model]
            graded = [r for r in sub if r["winner"] != "error"]
            checked = [r for r in sub if r["checks_total"]]
            assert result["tasks"] == len(sub)
            assert result["graded"] == len(graded)
            assert result["errors"] == len(sub) - len(graded)
            assert result["tasks_with_checks"] == len(checked)
            assert result["scored"] == sum(r["skill_score"] is not None and r["baseline_score"] is not None
                                           for r in graded)
            wins = sum(r["winner"] == "skill" for r in graded)
            assert result["win_rate"] == (wins / len(graded) if graded else None)
            assert (result["mean_score_delta"] is None) == (result["scored"] == 0)
            for key in ("checks_pass_skill", "checks_pass_baseline"):
                assert result[key] == (sum(r[key] for r in checked) / len(checked) if checked else None)
            json.dumps(result, allow_nan=False)


def test_heldout_no_observations():
    result = run_heldout.summarize([])
    for key in ("win_rate", "sign_test_p", "mean_score_delta", "checks_pass_skill", "checks_pass_baseline"):
        assert result[key] is None
    assert result["win_rate_ci95"] == (None, None)
    json.dumps(result, allow_nan=False)
