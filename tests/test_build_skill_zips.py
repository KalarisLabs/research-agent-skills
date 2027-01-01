"""Verify the actual release contents, including nested files and executable scripts."""

import hashlib
import json
import subprocess
from zipfile import ZipFile

import build_skill_zips as zips
import pytest


def test_catalog_roundtrip(tmp_path):
    first, second = tmp_path / "first", tmp_path / "second"
    assert zips.main(["--output", str(first)]) == 0
    assert zips.main(["--output", str(second)]) == 0
    catalog = json.loads(subprocess.check_output(["git", "show", f"HEAD:{zips.CATALOG}"], cwd=zips.ROOT))
    names = {entry["name"] for entry in catalog["skills"]}
    assert {p.stem for p in first.glob("*.zip")} == {p.stem for p in second.glob("*.zip")} == names

    # Verify the archive against Git's tree and blob IDs.
    tree = subprocess.check_output(["git", "ls-tree", "-r", "-z", "HEAD:skills"], cwd=zips.ROOT)
    expected = {}
    notices = {}
    for entry in tree.decode().split("\0"):
        if entry:
            metadata, path = entry.split("\t", 1)
            if path in {"LICENSE", "THIRD_PARTY_NOTICES.md"}:
                notices[path] = int(metadata.split()[0], 8), metadata.split()[2]
            elif "/" in path:
                expected[path] = int(metadata.split()[0], 8), metadata.split()[2]
    for name in names:
        for notice, entry in notices.items():
            path = f"{name}/{notice}"
            if path in expected:
                path = f"{name}/COLLECTION_{notice}"
            expected[path] = entry
        filename = f"{name}.zip"
        assert (first / filename).read_bytes() == (second / filename).read_bytes()
        with ZipFile(first / filename) as archive:
            assert f"{name}/SKILL.md" in archive.namelist()
            assert archive.namelist() == sorted(archive.namelist())
            for info in archive.infolist():
                assert info.filename.startswith(f"{name}/")
                mode, blob = expected.pop(info.filename)
                assert info.external_attr >> 16 == mode
                assert info.date_time == (1980, 1, 1, 0, 0, 0)
                content = archive.read(info)
                header = f"blob {len(content)}\0".encode()
                assert hashlib.sha1(header + content, usedforsecurity=False).hexdigest() == blob
    assert not expected


def test_stale_package_stops_build(tmp_path, capsys):
    # A real previous package under an obsolete filename must not be silently published.
    source = zips.ROOT / "skills/apa7/SKILL.md"
    old = tmp_path / "apa7-previous.zip"
    with ZipFile(old, "w") as archive:
        archive.write(source, "apa7/SKILL.md")
    original = old.read_bytes()
    assert zips.main(["--output", str(tmp_path)]) == 1
    assert old.name in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == [old]
    assert old.read_bytes() == original


def test_missing_root_is_reported():
    files, catalog = zips.snapshot()
    files.pop("apa7")
    with pytest.raises(ValueError, match="apa7: missing SKILL.md"):
        zips.validate(files, catalog)
