"""Safety checks for extracting a skill from a release tarball."""

import io
import tarfile

import pytest

from research_agent_skills.install import extract_skill_from_tar


def _tar(tmp_path, members):
    path = tmp_path / "release.tar.gz"
    with tarfile.open(path, "w:gz") as tar:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return path


def test_extracts_only_the_named_skill(tmp_path):
    tar_path = _tar(tmp_path, {
        "repo-1.0/skills/foo/SKILL.md": b"foo",
        "repo-1.0/skills/foo-bar/SKILL.md": b"foo-bar",
    })
    dest = tmp_path / "out" / "foo"
    extract_skill_from_tar(tar_path, "foo", dest)
    assert (dest / "SKILL.md").read_bytes() == b"foo"
    assert not (dest.parent / "foo-bar").exists()
    assert [p.name for p in dest.iterdir()] == ["SKILL.md"]


def test_rejects_path_traversal(tmp_path):
    tar_path = _tar(tmp_path, {
        "repo-1.0/skills/foo/SKILL.md": b"ok",
        "repo-1.0/skills/foo/../../../../escaped.txt": b"bad",
    })
    dest = tmp_path / "a" / "b" / "c" / "foo"
    with pytest.raises(RuntimeError, match="unsafe path"):
        extract_skill_from_tar(tar_path, "foo", dest)
    assert not any(p.name == "escaped.txt" for p in tmp_path.rglob("*"))
