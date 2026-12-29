"""tools/build_contributors.py: the contributor picture in the README. No network."""

from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import build_contributors as bc  # noqa: E402


def pull(login, uid=1, merged="2026-12-29T00:00:00Z", kind="User"):
    return {"merged_at": merged, "user": {"login": login, "id": uid, "type": kind}}


def pages(*batches):
    """A fake API that returns one batch per page."""
    def get(url):
        n = int(url.rsplit("=", 1)[1])
        return json.dumps(batches[n - 1] if n <= len(batches) else []).encode(), "application/json"
    return get


def test_only_people_with_a_merged_pull_request_count():
    people = bc.merged_authors(pages([
        pull("zoe", 1), pull("ann", 2), pull("bob", 3), pull("bob", 3),
        pull("closed-only", 4, merged=None), pull("dependabot[bot]", 5, kind="Bot"), pull("kalaris-labs", 6),
        {"merged_at": "2026-12-29T00:00:00Z", "user": None},  # a deleted account
    ]))
    assert people == [{"login": "bob", "id": 3}, {"login": "ann", "id": 2}, {"login": "zoe", "id": 1}]


def test_reads_every_page():
    people = bc.merged_authors(pages([pull("ann", 1)] * 100, [pull("bob", 2)]))
    assert [p["login"] for p in people] == ["ann", "bob"]


def test_picture_must_be_an_image():
    assert bc.picture(1, lambda _url: (b"x", "image/png")) == "data:image/png;base64,eA=="
    with pytest.raises(ValueError, match="content type"):
        bc.picture(1, lambda _url: (b"<html>", "text/html"))


def test_svg_is_valid_and_holds_everyone():
    people = [{"login": f"person-{i}", "picture": "data:image/png;base64,eA=="} for i in range(11)]
    people.append({"login": "a<b>&\"a-very-long-name", "picture": "data:image/png;base64,eA=="})
    svg = bc.render(people)
    root = ET.fromstring(svg)  # noqa: S314 - our own output
    ns = "{http://www.w3.org/2000/svg}"
    assert len(root.findall(f".//{ns}image")) == 12
    assert [t.text for t in root.findall(f".//{ns}title")][-1] == "a<b>&\"a-very-long-name"
    assert root.get("aria-label", "").startswith("12 contributors")
    assert "http" not in svg.replace("http://www.w3.org/2000/svg", "")  # nothing is loaded from elsewhere


def test_no_contributors_does_not_overwrite_the_picture(monkeypatch, tmp_path):
    monkeypatch.setattr(bc, "merged_authors", lambda: [])
    with pytest.raises(SystemExit, match="no contributors"):
        bc.main(["--out", str(tmp_path / "c.svg")])
    assert not (tmp_path / "c.svg").exists()
