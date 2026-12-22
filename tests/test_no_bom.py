"""No tracked text file may start with a UTF-8 BOM (it breaks frontmatter detection in strict parsers)."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".txt", ".toml", ".ts", ".tsx", ".mjs", ".astro", ".css"}


def test_no_tracked_text_file_has_bom() -> None:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
    bad = []
    for name in out.decode("utf-8").split("\0"):
        path = ROOT / name
        if name and path.suffix.lower() in TEXT_SUFFIXES and path.is_file():
            with path.open("rb") as fh:
                if fh.read(3) == b"\xef\xbb\xbf":
                    bad.append(name)
    assert not bad, f"files with UTF-8 BOM: {bad}"


def test_validator_rejects_bom(tmp_path: Path) -> None:
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import validate

    skill = tmp_path / "demo"
    skill.mkdir()
    (skill / "references").mkdir()
    ref = skill / "references" / "a.md"
    ref.write_bytes(b"\xef\xbb\xbf# hi\n")
    rep = validate.Report()
    validate.check_files(skill, rep)
    assert any("BOM" in e for e in rep.errors)
