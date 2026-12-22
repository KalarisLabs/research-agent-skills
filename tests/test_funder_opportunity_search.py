"""Offline tests for funder-opportunity-search (network is mocked)."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys

from common import SKILLS_DIR

SCRIPT = SKILLS_DIR / "funder-opportunity-search" / "scripts" / "search_opportunities.py"
spec = importlib.util.spec_from_file_location("search_opportunities", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

GRANTS = {
    "errorcode": 0,
    "data": {
        "oppHits": [
            {
                "id": "1",
                "number": "X-1",
                "title": "T",
                "agencyCode": "NSF",
                "openDate": "12/10/2020",
                "closeDate": "",
                "oppStatus": "posted",
            },
            {
                "id": "2",
                "number": "X-2",
                "title": "U",
                "agencyCode": "DOE",
                "openDate": "01/01/2027",
                "closeDate": "03/13/2027",
                "oppStatus": "posted",
            },
        ]
    },
}


def test_grants_rows_never_claim_verified_deadline():
    rows = mod.normalise_grants(GRANTS)
    assert all(r["deadline_verified"] is False for r in rows)
    assert rows[0]["close_date"] is None and "rolling" in rows[0]["note"]
    assert rows[1]["close_date"] == "03/13/2027"


def test_grants_request_shape():
    assert mod.build_grants_request("eco", "posted, forecasted", 5) == {
        "keyword": "eco",
        "oppStatuses": "posted|forecasted",
        "rows": 5,
    }


def test_reporter_and_nsf_normalise():
    r = mod.normalise_reporter(
        {"results": [{"project_num": "1R01", "project_title": "t", "opportunity_number": "PA-1"}]}
    )
    assert r[0]["opportunity_number"] == "PA-1" and "not an open call" in r[0]["note"]
    n = mod.normalise_nsf({"response": {"award": [{"id": "9", "title": "t"}]}})
    assert n[0]["url"].endswith("AWD_ID=9")
    assert mod.normalise_nsf({"response": {}}) == []


def test_main_with_mock(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(mod, "_http", lambda url, body=None: GRANTS)
    out = tmp_path / "o.json"
    assert mod.main(["grants", "eco", "--out", str(out)]) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["count"] == 2


def test_empty_result_is_flagged(monkeypatch, capsys):
    monkeypatch.setattr(mod, "_http", lambda url, body=None: {"data": {"oppHits": []}})
    assert mod.main(["grants", "zzzz"]) == 0
    assert json.loads(capsys.readouterr().out)["empty"] is True


def test_source_error_exit_1(monkeypatch):
    import urllib.error

    def boom(url, body=None):
        raise urllib.error.URLError("down")

    monkeypatch.setattr(mod, "_http", boom)
    assert mod.main(["grants", "x"]) == 1


def test_usage_errors():
    for args in (
        ["grants"],
        ["reporter", "x", "--detail", "5"],
        ["grants", "--detail", "abc"],
        ["grants", "x", "--rows", "0"],
    ):
        assert mod.main(args) == 2


def test_dry_run_cli_no_network():
    r = subprocess.run(
        [sys.executable, str(SCRIPT), "grants", "ecology", "--dry-run"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )
    assert r.returncode == 0 and "search2" in r.stdout
