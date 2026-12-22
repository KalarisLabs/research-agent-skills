"""Tests for dataset-deposit: build_datacite.py and deposit_dry_run.py. Fully offline (fake HTTP opener)."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest
from common import SKILLS_DIR

SKILL = SKILLS_DIR / "dataset-deposit"
BUILD = SKILL / "scripts" / "build_datacite.py"
DRY = SKILL / "scripts" / "deposit_dry_run.py"

META = {
    "title": "Survey of widget use",
    "creators": [
        {"family": "Doe", "given": "Jane", "orcid": "0000-0002-1825-0097", "affiliation": "Example University"}
    ],
    "publisher": "Zenodo",
    "publication_year": 2026,
    "resource_type": "Dataset",
    "description": "Responses from 120 participants & coding notes.",
    "keywords": ["survey", "widgets"],
    "license": {"id": "cc-by-4.0", "url": "https://creativecommons.org/licenses/by/4.0/"},
    "version": "1.0",
}


def run(script: Path, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    import os

    e = {**os.environ, **(env or {})}
    e.pop("ZENODO_SANDBOX_TOKEN", None) if env is None else None
    return subprocess.run(
        [sys.executable, str(script), *args], capture_output=True, text=True, encoding="utf-8", timeout=60, env=e
    )


def write(tmp: Path, meta: dict, name: str = "meta.json") -> Path:
    p = tmp / name
    p.write_text(json.dumps(meta), encoding="utf-8")
    return p


def test_orcid_checksum():
    sys.path.insert(0, str(SKILL / "scripts"))
    import build_datacite as b

    assert b.orcid_checksum_ok("0000-0002-1825-0097")
    assert b.orcid_checksum_ok("0000-0001-5109-3700")
    assert not b.orcid_checksum_ok("0000-0002-1825-0098")


def test_valid_metadata_builds_both_formats(tmp_path: Path):
    m = write(tmp_path, META)
    r = run(BUILD, str(m), "--datacite", str(tmp_path / "dc.json"), "--zenodo", str(tmp_path / "z.json"))
    assert r.returncode == 0, r.stdout + r.stderr
    dc = json.loads((tmp_path / "dc.json").read_text(encoding="utf-8"))["data"]["attributes"]
    assert dc["creators"][0]["name"] == "Doe, Jane" and dc["types"]["resourceTypeGeneral"] == "Dataset"
    assert dc["creators"][0]["nameIdentifiers"][0]["nameIdentifier"] == "https://orcid.org/0000-0002-1825-0097"
    assert dc["publicationYear"] == 2026 and "doi" not in dc  # no DOI is invented
    z = json.loads((tmp_path / "z.json").read_text(encoding="utf-8"))["metadata"]
    assert z["upload_type"] == "dataset" and z["creators"][0]["orcid"] == "0000-0002-1825-0097"
    assert z["description"] == "Responses from 120 participants &amp; coding notes." and z["license"] == "cc-by-4.0"


@pytest.mark.parametrize(
    "change,code",
    [
        ({"title": ""}, "missing-title"),
        ({"publisher": None}, "missing-publisher"),
        ({"creators": []}, "missing-creators"),
        ({"publication_year": 20260}, "bad-publication-year"),
        ({"resource_type": "Dataset2"}, "bad-resource-type"),
        ({"doi": "doi:abc"}, "bad-doi"),
        ({"description": "TODO write this"}, "placeholder"),
        ({"creators": [{"family": "Doe", "orcid": "0000-0002-1825-0098"}]}, "orcid-checksum"),
        ({"creators": [{"family": "Doe", "orcid": "1234"}]}, "bad-orcid"),
    ],
)
def test_validation_errors(tmp_path: Path, change: dict, code: str):
    r = run(BUILD, str(write(tmp_path, {**META, **change})), "--check", "--json", "-")
    assert r.returncode == 1
    assert code in {f["code"] for f in json.loads(r.stdout)["findings"]}


def test_errors_write_no_outputs_and_bad_input(tmp_path: Path):
    out = tmp_path / "dc.json"
    bad_title = run(BUILD, str(write(tmp_path, {**META, "title": ""})), "--datacite", str(out))
    assert bad_title.returncode == 1
    assert not out.exists()
    missing = run(BUILD, str(tmp_path / "missing.json"), "--check")
    assert missing.returncode == 2
    no_action = run(BUILD, str(write(tmp_path, META)))
    assert no_action.returncode == 2


def test_zenodo_readiness_flags(tmp_path: Path):
    meta = {k: v for k, v in META.items() if k not in ("license", "description")}
    r = run(BUILD, str(write(tmp_path, meta)), "--check", "--json", "-")
    rep = json.loads(r.stdout)
    assert r.returncode == 0 and rep["ok"] and not rep["zenodo_ready"]


def make_files(tmp: Path) -> Path:
    d = tmp / "data"
    d.mkdir()
    (d / "a.csv").write_text("x\n1\n", encoding="utf-8")
    (d / "README.md").write_text("hello", encoding="utf-8")
    return d


def zenodo_meta(tmp: Path, **change) -> Path:
    md = {
        "upload_type": "dataset",
        "title": "T",
        "creators": [{"name": "Doe, Jane"}],
        "description": "d",
        "access_right": "open",
        "license": "cc-by-4.0",
        **change,
    }
    return write(tmp, {"metadata": md}, "z.json")


def test_dry_run_plan_has_no_network(tmp_path: Path):
    r = run(DRY, "--metadata", str(zenodo_meta(tmp_path)), "--files", str(make_files(tmp_path)), "--json", "-")
    rep = json.loads(r.stdout)
    assert r.returncode == 0 and rep["ok"] and rep["live"] is None and rep["n_files"] == 2
    assert rep["host"] == "https://sandbox.zenodo.org" and "NOT performed" in rep["publish"]
    assert rep["requests"][0]["url"].startswith("https://sandbox.zenodo.org/api/deposit/depositions")
    assert all(len(f["sha256"]) == 64 for f in rep["files"]) and "redacted" in rep["headers"]["Authorization"]


def test_dry_run_flags_secrets_limits_and_metadata(tmp_path: Path):
    d = make_files(tmp_path)
    (d / ".env").write_text("TOKEN=abc", encoding="utf-8")
    r = run(
        DRY,
        "--metadata",
        str(zenodo_meta(tmp_path, description="")),
        "--files",
        str(d),
        "--max-files",
        "2",
        "--json",
        "-",
    )
    codes = {f["code"] for f in json.loads(r.stdout)["findings"]}
    assert r.returncode == 1 and {"secret-or-vcs-file", "too-many-files", "metadata-missing"} <= codes


def test_refuses_production_host_and_missing_token(tmp_path: Path):
    args = ["--metadata", str(zenodo_meta(tmp_path)), "--files", str(make_files(tmp_path))]
    prod = run(DRY, *args, "--host", "https://zenodo.org")
    assert prod.returncode == 2
    r = run(DRY, *args, "--sandbox-live")
    assert r.returncode == 2 and "ZENODO_SANDBOX_TOKEN" in r.stderr
    missing_meta = run(DRY, "--metadata", "nope.json", "--files", str(tmp_path))
    assert missing_meta.returncode == 2


def test_live_path_with_fake_opener_never_publishes(tmp_path: Path, monkeypatch):
    sys.path.insert(0, str(SKILL / "scripts"))
    import deposit_dry_run as d

    calls: list[tuple[str, str]] = []

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def opener(req, timeout=0):
        calls.append((req.get_method(), req.full_url))
        assert req.headers["Authorization"] == "Bearer sbx-token" and timeout > 0
        body = (
            {
                "id": 7,
                "state": "unsubmitted",
                "links": {
                    "bucket": "https://sandbox.zenodo.org/api/files/abc",
                    "html": "https://sandbox.zenodo.org/deposit/7",
                },
                "metadata": {"prereserve_doi": {"doi": "10.5072/zenodo.7"}},
            }
            if req.get_method() == "POST"
            else {}
        )
        return Resp(json.dumps(body).encode())

    monkeypatch.setenv("ZENODO_SANDBOX_TOKEN", "sbx-token")
    out = tmp_path / "plan.json"
    rc = d.main(
        [
            "--metadata",
            str(zenodo_meta(tmp_path)),
            "--files",
            str(make_files(tmp_path)),
            "--sandbox-live",
            "--json",
            str(out),
        ],
        opener=opener,
    )
    rep = json.loads(out.read_text(encoding="utf-8"))
    assert rc == 0 and rep["live"]["deposition_id"] == 7 and rep["live"]["prereserved_doi"] == "10.5072/zenodo.7"
    assert calls[0] == ("POST", "https://sandbox.zenodo.org/api/deposit/depositions")
    assert calls[1] == ("PUT", "https://sandbox.zenodo.org/api/deposit/depositions/7")
    assert sorted(c[1] for c in calls[2:]) == [
        "https://sandbox.zenodo.org/api/files/abc/data/README.md",
        "https://sandbox.zenodo.org/api/files/abc/data/a.csv",
    ]
    assert not any("publish" in url for _, url in calls)


def _import_deposit():
    sys.path.insert(0, str(SKILL / "scripts"))
    import deposit_dry_run as d

    return d


def test_ordinary_research_file_names_are_not_mistaken_for_secrets():
    d = _import_deposit()
    rx = d._secret_re()
    for fine in ("data/conversations.csv", "universal_survey.csv", "data/tokenized_corpus.jsonl",
                 "tokens_per_doc.csv", "private_beta_feedback.csv", "secretary_notes.txt", "README.md"):
        assert not rx.search(fine), fine
    for blocked in ("id_rsa", "home/.ssh/id_ed25519.pub", ".env", "data/.git/config", "server.pem", "db_password.txt",
                    "aws-credentials.json", "config/secrets.yaml", "access_token.txt", "token.json", "my_private_key.txt"):
        assert rx.search(blocked), blocked


def test_symlinks_are_refused_in_plan_and_live(tmp_path: Path):
    d = _import_deposit()
    secret = tmp_path / "outside" / "id_data"
    secret.parent.mkdir()
    secret.write_text("private", encoding="utf-8")
    folder = tmp_path / "deposit"
    folder.mkdir()
    link = folder / "results.csv"
    try:
        link.symlink_to(secret)
    except (OSError, NotImplementedError):
        pytest.skip("symlinks not available on this platform")
    files = d.collect([str(folder)])
    assert [name for _, name in files] == ["deposit/results.csv"]
    rep = d.plan(files, {"metadata": {k: "x" for k in d.REQUIRED_META}}, 100, 10**6)
    assert not rep["ok"] and "symlink" in {f["code"] for f in rep["findings"]}
    with pytest.raises(ValueError, match="symbolic link"):
        d.live_sandbox(files, {}, "tok", opener=lambda *a, **k: pytest.fail("no request may be sent"))


@pytest.mark.parametrize("bucket", ["https://evil.example.net/api/files/x", "http://sandbox.zenodo.org/api/files/x",
                                    "https://sandbox.zenodo.org.evil.net/api/files/x"])
def test_live_upload_refuses_off_sandbox_bucket_url(tmp_path: Path, bucket: str):
    d = _import_deposit()
    f = tmp_path / "a.csv"
    f.write_text("x\n", encoding="utf-8")
    sent: list[str] = []

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def opener(req, timeout=0):
        sent.append(req.full_url)
        return Resp(json.dumps({"id": 1, "links": {"bucket": bucket}}).encode())

    with pytest.raises(ValueError, match="not on https://sandbox.zenodo.org"):
        d.live_sandbox([(f, "a.csv")], {"title": "t"}, "tok", opener=opener)
    assert sent == ["https://sandbox.zenodo.org/api/deposit/depositions"]  # nothing uploaded, no token sent elsewhere


def test_default_opener_does_not_follow_redirects():
    import urllib.request

    d = _import_deposit()
    req = urllib.request.Request("https://sandbox.zenodo.org/x")
    assert d._NoRedirect().redirect_request(req, None, 302, "Found", {}, "https://evil.example.net/") is None
