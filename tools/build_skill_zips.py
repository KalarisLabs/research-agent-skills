"""Build reproducible, single-folder skill ZIPs from the current Git commit (HEAD).

Run after tools/validate.py and tools/build_catalog.py --check, as in release.yml.
The validated catalog supplies the parsed YAML fields without a YAML dependency.
"""

from __future__ import annotations

import argparse
import io
import json
import re
import subprocess
import sys
import tarfile
import tempfile
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
CATALOG = "catalog/skills.json"
MAX_SKILL_BYTES = 15 * 1024 * 1024  # Repository policy in validate.py, not a Claude.ai upload limit.


# Relative archive path, Unix mode and unmodified file contents.
Member = tuple[str, int, bytes]


def snapshot() -> tuple[dict[str, list[Member]], list[dict]]:
    """Read one revision, including executable bits, without local caches or line-ending changes."""
    data = subprocess.check_output(
        ["git", "archive", "--format=tar", "HEAD", "--", "skills", CATALOG], cwd=ROOT,
    )
    groups = defaultdict(list)
    notices = {}
    catalog = []
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as source:
        for entry in source:
            if entry.isdir():
                continue
            if not entry.isfile() or "\\" in entry.name:
                raise ValueError(f"unsupported archive member: {entry.name}")
            if entry.name == CATALOG:
                catalog = json.load(source.extractfile(entry))["skills"]
                continue
            member = entry.name.removeprefix("skills/")
            name, sep, _ = member.partition("/")
            if sep:
                mode = 0o100755 if entry.mode & 0o111 else 0o100644
                groups[name].append((member, mode, source.extractfile(entry).read()))
            elif name in {"LICENSE", "THIRD_PARTY_NOTICES.md"}:
                notices[name] = source.extractfile(entry).read()
    if notices.keys() != {"LICENSE", "THIRD_PARTY_NOTICES.md"}:
        raise ValueError("missing collection license or third-party notices")
    for name, files in groups.items():
        for filename, content in notices.items():
            # Keep a skill's own LICENSE intact when it ships one.
            if any(path == f"{name}/{filename}" for path, _, _ in files):
                filename = f"COLLECTION_{filename}"
            files.append((f"{name}/{filename}", 0o100644, content))
    return dict(groups), catalog


def validate(groups: dict[str, list[Member]], catalog: list[dict]) -> None:
    """Report incompatible packages before writing any archives."""
    descriptions = {entry["name"]: entry["description"] for entry in catalog}
    errors = []
    if not groups or len(descriptions) != len(catalog):
        raise ValueError("empty skill inventory or duplicate catalog entries")
    for name in sorted(groups.keys() | descriptions.keys()):
        files = groups.get(name, [])
        paths = [member for member, _, _ in files]
        if f"{name}/SKILL.md" not in paths:
            errors.append(f"{name}: missing SKILL.md")
        if len(paths) != len({p.casefold() for p in paths}):
            errors.append(f"{name}: filenames collide on case-insensitive systems")
        reserved = "claude" in name or "anthropic" in name
        if len(name) > 64 or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or reserved:
            errors.append(f"{name}: invalid or reserved skill name")
        desc = descriptions.get(name)
        if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024 or "<" in desc or ">" in desc:
            errors.append(f"{name}: missing or invalid catalog description")
        if sum(len(content) for _, _, content in files) > MAX_SKILL_BYTES:
            errors.append(f"{name}: exceeds the repository's skill size limit")
    if errors:
        raise ValueError("\n".join(errors))


def build(output: Path) -> int:
    """Stage all packages before replacing any previous builds."""
    groups, catalog = snapshot()
    validate(groups, catalog)
    expected = {f"{name}.zip" for name in groups}
    stale = sorted(p.name for p in output.glob("*.zip") if p.name not in expected)
    if stale:
        raise ValueError(f"unexpected ZIPs in {output}: {', '.join(stale)}")
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        for name, files in sorted(groups.items()):
            with ZipFile(Path(tmp) / f"{name}.zip", "w") as archive:
                for member, mode, content in sorted(files):
                    # ZipInfo defaults to 1980-01-01 and ZIP_STORED, independent of mtime and zlib.
                    info = ZipInfo(member)
                    info.create_system = 3
                    info.external_attr = mode << 16
                    archive.writestr(info, content)
        for path in Path(tmp).glob("*.zip"):
            path.replace(output / path.name)
    return len(groups)


def main(argv: list[str] | None = None) -> int:
    """Build the full catalog or report the failing inputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist/skills", help="directory (default: dist/skills)")
    args = parser.parse_args(argv)
    try:
        count = build(args.output)
    except (ValueError, OSError, tarfile.TarError, subprocess.CalledProcessError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Built {count} skill ZIPs in {args.output}")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
