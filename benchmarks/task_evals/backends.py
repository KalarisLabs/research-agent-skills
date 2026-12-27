"""Model backends, call cache and error handling for the task-eval harness.

Two backends:

    claude-cli      the `claude -p` CLI (Claude Code login or ANTHROPIC_API_KEY)
    openai-compat   any OpenAI-compatible /chat/completions server: Ollama, vLLM, LM Studio,
                    llama.cpp server, OpenRouter. API key read from an environment variable.

A model is named by a spec string:

    claude-haiku-4-5                               claude-cli (the default when no prefix is given)
    claude-cli:claude-opus-5-5                     claude-cli, explicit
    openai-compat:qwen3:8b@http://localhost:11434/v1   openai-compat, model "qwen3:8b" at that base URL
    openai-compat:gpt-oss-20b                      openai-compat, base URL from --base-url

Why this module exists: the 2026-10 held-out run errored on 262 of 330 jobs because the Claude subscription hit
its session limit. The old harness cached the limit message as a generic error, did not record it, and kept
sending the remaining jobs. Errors are now classified (quota / transient / fatal). Transient errors are retried
with backoff. A quota error stops the run, and the remaining jobs are reported as aborted, not silently skipped.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

BACKENDS = ("claude-cli", "openai-compat")
DEFAULT_BASE_URL = "http://localhost:11434/v1"  # Ollama's OpenAI-compatible endpoint
DEFAULT_API_KEY_ENV = "OPENAI_API_KEY"
LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")

# Order matters: a quota message often also says "limit", so quota is tested first.
QUOTA_RE = re.compile(
    r"session limit|usage limit|weekly limit|hit your (?:\w+ )?limit|credit balance is too low|insufficient_quota|"
    r"exceeded your current quota|out of credits|billing",
    re.I,
)
TRANSIENT_RE = re.compile(
    r"rate.?limit|\b429\b|overloaded|\b52[0-9]\b|\b50[234]\b|timed? ?out|timeout|temporarily unavailable|"
    r"connection (?:reset|refused|aborted|error)|try again",
    re.I,
)
THINK_RE = re.compile(r"<think>.*?</think>\s*", re.S | re.I)


def classify_error(message: str) -> str:
    """Return 'quota', 'transient' or 'fatal' for an error message."""
    if QUOTA_RE.search(message or ""):
        return "quota"
    if TRANSIENT_RE.search(message or ""):
        return "transient"
    return "fatal"


@dataclass
class Completion:
    """One model reply. `error_kind` is '' on success, else quota / transient / fatal / aborted."""

    text: str = ""
    cost: float = 0.0
    error: bool = False
    error_kind: str = ""
    detail: str = ""


class Backend:
    """A model provider. `complete` makes exactly one attempt; retries live in `Caller`."""

    name = "base"

    def cache_namespace(self) -> str:
        """Extra cache-key text so the same model name on two servers never shares cache entries."""
        return ""

    def complete(self, model: str, prompt: str, system: str = "") -> Completion:  # pragma: no cover - abstract
        """Send one request."""
        raise NotImplementedError


class ClaudeCLIBackend(Backend):
    """`claude -p` with tools, slash commands, session files and user MCP servers disabled."""

    name = "claude-cli"

    def __init__(self, workdir: str | None = None, timeout: int = 900, budget_usd: float | None = None,
                 exe: str | None = None, runner: Callable[..., subprocess.CompletedProcess] = subprocess.run):
        """Store settings. `runner` is injectable so tests never start the real CLI."""
        self.workdir = workdir or tempfile.mkdtemp(prefix="task-evals-")
        self.timeout, self.budget_usd, self.exe, self.runner = timeout, budget_usd, exe, runner

    def _system_file(self, system: str) -> Path:
        """Write the system text to a content-addressed file in the scratch dir (one file per distinct text)."""
        path = Path(self.workdir) / f"system-{hashlib.sha256(system.encode()).hexdigest()[:16]}.md"
        if not path.exists():
            path.write_text(system, encoding="utf-8")
        return path

    def build_cmd(self, model: str, system: str = "") -> list[str]:
        """Command line for one call."""
        exe = self.exe or shutil.which("claude")
        if not exe:
            raise FileNotFoundError("claude CLI not found on PATH (install Claude Code and log in)")
        cmd = [exe, "-p", *(["--model", model] if model else []), "--output-format", "json",
               "--disable-slash-commands", "--tools", "", "--no-session-persistence", "--strict-mcp-config"]
        if system:
            cmd += ["--append-system-prompt-file", str(self._system_file(system))]
        if self.budget_usd:
            cmd += ["--max-budget-usd", str(self.budget_usd)]
        return cmd

    def complete(self, model: str, prompt: str, system: str = "") -> Completion:
        """Run the CLI once and parse its JSON result."""
        try:
            cmd = self.build_cmd(model, system)
        except FileNotFoundError as exc:
            return Completion(error=True, error_kind="fatal", detail=str(exc))
        try:
            res = self.runner(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8",
                              timeout=self.timeout, cwd=self.workdir)
        except subprocess.TimeoutExpired:
            return Completion(error=True, error_kind="transient", detail=f"timed out after {self.timeout}s")
        try:
            out = json.loads(res.stdout)
        except (json.JSONDecodeError, TypeError):
            msg = f"exit {res.returncode}: {(res.stderr or res.stdout or '').strip()[:500]}"
            return Completion(error=True, error_kind=classify_error(msg), detail=msg)
        text = out.get("result", "") or ""
        cost = float(out.get("total_cost_usd") or 0.0)
        if out.get("is_error") or res.returncode != 0:
            msg = text or out.get("subtype", "") or (res.stderr or "")[:500]
            return Completion(text="", cost=cost, error=True, error_kind=classify_error(msg), detail=msg[:500])
        return Completion(text=text, cost=cost)


class OpenAICompatBackend(Backend):
    """POST {base_url}/chat/completions. Works with Ollama, vLLM, LM Studio, llama.cpp server, OpenRouter."""

    name = "openai-compat"

    def __init__(self, base_url: str = DEFAULT_BASE_URL, api_key_env: str | None = None, timeout: int = 600,
                 temperature: float | None = None, max_tokens: int | None = None,
                 opener: Callable[..., object] = urllib.request.urlopen):
        """Store settings. `opener` is injectable so tests never open a socket.

        Without `api_key_env`, OPENAI_API_KEY is used, except for a server on this computer: it gets no key.
        """
        self.base_url = base_url.rstrip("/")
        if api_key_env is None and urllib.parse.urlsplit(self.base_url).hostname not in LOCAL_HOSTS:
            api_key_env = DEFAULT_API_KEY_ENV
        self.api_key_env, self.timeout = api_key_env, timeout
        self.temperature, self.max_tokens, self.opener = temperature, max_tokens, opener

    def cache_namespace(self) -> str:
        """Base URL plus any explicit sampling settings, so changing them never reuses older answers.

        Unset settings add nothing, which keeps existing cache keys valid.
        """
        ns = self.base_url
        if self.temperature is not None:
            ns += f"|t={self.temperature}"
        if self.max_tokens is not None:
            ns += f"|m={self.max_tokens}"
        return ns

    def build_request(self, model: str, prompt: str, system: str = "") -> urllib.request.Request:
        """The HTTP request for one chat completion."""
        messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
        body: dict = {"model": model, "messages": messages, "stream": False}
        if self.temperature is not None:
            body["temperature"] = self.temperature
        if self.max_tokens is not None:
            body["max_tokens"] = self.max_tokens
        headers = {"Content-Type": "application/json", "User-Agent": "research-agent-skills-benchmark/1.0"}
        key = os.environ.get(self.api_key_env, "") if self.api_key_env else ""
        if key:
            headers["Authorization"] = f"Bearer {key}"
        return urllib.request.Request(f"{self.base_url}/chat/completions", data=json.dumps(body).encode("utf-8"),
                                      headers=headers, method="POST")

    def complete(self, model: str, prompt: str, system: str = "") -> Completion:
        """Send one request and return the assistant message, with any <think> block removed."""
        req = self.build_request(model, prompt, system)
        try:
            with self.opener(req, timeout=self.timeout) as r:  # type: ignore[attr-defined]
                out = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")[:500] if hasattr(exc, "read") else ""
            msg = f"HTTP {exc.code}: {body}"
            kind = classify_error(msg)
            if kind == "fatal" and (exc.code == 429 or exc.code >= 500):
                kind = "transient"
            return Completion(error=True, error_kind=kind, detail=msg)
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
            return Completion(error=True, error_kind="transient", detail=f"{type(exc).__name__}: {exc}"[:500])
        except json.JSONDecodeError as exc:
            return Completion(error=True, error_kind="fatal", detail=f"bad JSON from server: {exc}")
        try:
            content = out["choices"][0]["message"].get("content") or ""
        except (KeyError, IndexError, TypeError, AttributeError):
            msg = json.dumps(out.get("error", out))[:500] if isinstance(out, dict) else str(out)[:500]
            return Completion(error=True, error_kind=classify_error(msg), detail=msg)
        return Completion(text=THINK_RE.sub("", content).strip())


def parse_model_spec(spec: str, default_base_url: str = DEFAULT_BASE_URL) -> tuple[str, str, str | None]:
    """Split a model spec into (backend, model, base_url). See the module docstring for the syntax."""
    backend, _, rest = spec.partition(":")
    if backend not in BACKENDS or not rest:
        return "claude-cli", spec, None
    if backend == "claude-cli":
        return backend, rest, None
    model, sep, url = rest.rpartition("@")
    if not sep or not url.startswith(("http://", "https://")):
        return backend, rest, default_base_url
    return backend, model, url


def make_backend(spec: str, *, base_url: str = DEFAULT_BASE_URL, api_key_env: str | None = None,
                 workdir: str | None = None, timeout: int | None = None, budget_usd: float | None = None,
                 temperature: float | None = None) -> tuple[Backend, str]:
    """Build the backend for a model spec. Returns (backend, model name to send)."""
    kind, model, url = parse_model_spec(spec, base_url)
    if kind == "openai-compat":
        return OpenAICompatBackend(url or base_url, api_key_env, timeout or 600, temperature), model
    return ClaudeCLIBackend(workdir, timeout or 900, budget_usd), model


class Cache:
    """Append-only JSONL cache of model calls. Later lines win, so a successful retry replaces an error."""

    def __init__(self, path: Path):
        """Load existing records."""
        self.path, self.lock, self.data = path, threading.Lock(), {}
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    rec = json.loads(line)
                    self.data[rec["key"]] = rec
        path.parent.mkdir(parents=True, exist_ok=True)

    def get(self, key: str) -> dict | None:
        """Cached record or None."""
        return self.data.get(key)

    def put(self, key: str, rec: dict) -> None:
        """Store and append a record."""
        rec = {"key": key, **rec}
        with self.lock:
            self.data[key] = rec
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def cache_key(model: str, system: str, prompt: str, namespace: str = "", trial: int = 0) -> str:
    """Hash for one call. Trial 0 on the claude CLI keeps the legacy key so existing caches stay valid."""
    parts = f"{model}\0{system}\0{prompt}"
    if namespace or trial:
        parts = f"{namespace}\0{trial}\0{parts}"
    return hashlib.sha256(parts.encode()).hexdigest()


class Caller:
    """Cache, retries with backoff, per-model call statistics and a stop switch for quota errors."""

    def __init__(self, cache: Cache, retries: int = 3, backoff: float = 10.0,
                 sleep: Callable[[float], None] = time.sleep):
        """Configure retries. `sleep` is injectable for tests."""
        self.cache, self.retries, self.backoff, self.sleep = cache, retries, backoff, sleep
        self.stop = threading.Event()
        self.abort_reason = ""
        self.lock = threading.Lock()
        self.calls: Counter = Counter()
        self.errors: Counter = Counter()
        self.error_kinds: Counter = Counter()
        self.error_samples: dict[str, str] = {}

    def _count(self, label: str, rec: dict) -> None:
        """Record one call outcome."""
        with self.lock:
            self.calls[label] += 1
            if rec.get("error"):
                self.errors[label] += 1
                kind = rec.get("error_kind") or "fatal"
                self.error_kinds[kind] += 1
                self.error_samples.setdefault(kind, (rec.get("detail") or "")[:300])

    def call(self, backend: Backend, model: str, prompt: str, system: str = "", trial: int = 0,
             label: str | None = None) -> dict:
        """One logical call: cache lookup, then up to `retries` extra attempts for transient errors."""
        label = label or model
        if self.stop.is_set():
            rec = {"model": model, "text": "", "cost": 0.0, "error": True, "error_kind": "aborted",
                   "detail": f"not run: {self.abort_reason}"}
            self._count(label, rec)
            return rec
        key = cache_key(model, system, prompt, backend.cache_namespace(), trial)
        hit = self.cache.get(key)
        if hit and not hit.get("error"):
            self._count(label, hit)
            return hit
        comp = Completion(error=True, error_kind="fatal", detail="no attempt made")
        for attempt in range(self.retries + 1):
            comp = backend.complete(model, prompt, system)
            if not comp.error or comp.error_kind != "transient" or attempt == self.retries:
                break
            self.sleep(self.backoff * 2 ** attempt)
        if comp.error and comp.error_kind == "quota":
            self.abort_reason = self.abort_reason or f"quota exhausted on {label}: {comp.detail[:200]}"
            self.stop.set()
        rec = {"model": model, "backend": backend.name, **asdict(comp)}
        self.cache.put(key, rec)
        self._count(label, rec)
        return rec

    def stats(self) -> dict:
        """Per-label call and error counts, error kinds and one sample message per kind."""
        return {"calls": dict(self.calls), "errors": dict(self.errors), "error_kinds": dict(self.error_kinds),
                "error_samples": dict(self.error_samples), "aborted": self.stop.is_set(),
                "abort_reason": self.abort_reason}
