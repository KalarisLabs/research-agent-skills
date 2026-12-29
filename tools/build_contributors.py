"""Draw one SVG with the profile picture and handle of everyone who has had a pull request merged.

The pictures are embedded, so the SVG shows them in a README without contacting another service. People come from the
GitHub API. Bots and the organization's own account are left out. The order is most merged pull requests first.

.github/workflows/contributors.yml runs this after merges and publishes the result to the `contributor-pictures` branch.

Usage:
    uv run tools/build_contributors.py --out contributors.svg      # set GITHUB_TOKEN to avoid API rate limits
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.request
from collections import Counter
from collections.abc import Callable
from html import escape
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import REPO_SLUG  # noqa: E402

API = f"https://api.github.com/repos/{REPO_SLUG}/pulls?state=closed&per_page=100&page="
NOT_PEOPLE = {"kalaris-labs", "codesmith-bot", "claude"}
IMAGE_TYPES = {"image/png", "image/jpeg", "image/gif", "image/webp"}
COLUMNS, CELL_W, CELL_H, SIZE, MARGIN = 8, 112, 104, 64, 8
MAX_PAGES = 100


def fetch(url: str) -> tuple[bytes, str]:
    """(body, content type). The token is only sent to the API host."""
    headers = {"User-Agent": "research-agent-skills-contributors"}
    if url.startswith("https://api.github.com/") and (token := os.environ.get("GITHUB_TOKEN")):
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:  # noqa: S310
        return r.read(), r.headers.get_content_type()


def merged_authors(get: Callable[[str], tuple[bytes, str]] = fetch) -> list[dict[str, Any]]:
    """[{login, id}], most merged pull requests first, then by handle."""
    count: Counter[str] = Counter()
    ids: dict[str, int] = {}
    for page in range(1, MAX_PAGES + 1):
        pulls = json.loads(get(API + str(page))[0])
        for pull in pulls:
            user = pull.get("user") or {}
            login = user.get("login", "")
            if pull.get("merged_at") and user.get("type") == "User" and login.lower() not in NOT_PEOPLE:
                count[login] += 1
                ids[login] = int(user["id"])
        if len(pulls) < 100:
            break
    return [{"login": n, "id": ids[n]} for n in sorted(count, key=lambda n: (-count[n], n.lower()))]


def picture(user_id: int, get: Callable[[str], tuple[bytes, str]] = fetch) -> str:
    """The profile picture as a data URI."""
    body, kind = get(f"https://avatars.githubusercontent.com/u/{user_id}?v=4&s={SIZE * 2}")
    if kind not in IMAGE_TYPES or not body:
        raise ValueError(f"unexpected content type {kind!r} for the picture of user {user_id}")
    return f"data:{kind};base64,{base64.b64encode(body).decode('ascii')}"


def render(people: list[dict[str, Any]]) -> str:
    """The SVG. Each entry needs login and picture."""
    rows = -(-len(people) // COLUMNS)
    width, height = COLUMNS * CELL_W + 2 * MARGIN, rows * CELL_H + 2 * MARGIN
    names = ", ".join(p["login"] for p in people)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="{escape(f"{len(people)} contributors: {names}")}">',
        "<style>text{font:12px -apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;"
        "text-anchor:middle;fill:#59636e}circle{fill:none;stroke:#8b949e;stroke-opacity:.4}"
        "@media(prefers-color-scheme:dark){text{fill:#9198a1}}</style>",
        f'<defs><clipPath id="c"><circle cx="{SIZE / 2:g}" cy="{SIZE / 2:g}" r="{SIZE / 2:g}"/></clipPath></defs>',
    ]
    for i, person in enumerate(people):
        row, col = divmod(i, COLUMNS)
        in_row = min(COLUMNS, len(people) - row * COLUMNS)
        x = width / 2 + (col - in_row / 2) * CELL_W + (CELL_W - SIZE) / 2  # centre the last row
        login = person["login"]
        label = login if len(login) <= 14 else login[:13] + "…"
        out.append(
            f'<g transform="translate({x:g} {MARGIN + row * CELL_H + 6})"><title>{escape(login)}</title>'
            f'<image width="{SIZE}" height="{SIZE}" clip-path="url(#c)" preserveAspectRatio="xMidYMid slice" '
            f'href="{escape(person["picture"])}"/>'
            f'<circle cx="{SIZE / 2:g}" cy="{SIZE / 2:g}" r="{SIZE / 2 - .5:g}"/>'
            f'<text x="{SIZE / 2:g}" y="{SIZE + 18}">{escape(label)}</text></g>')
    return "\n".join([*out, "</svg>"]) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    people = merged_authors()
    if not people:
        sys.exit("no contributors found; keeping the published picture")
    for person in people:
        person["picture"] = picture(person["id"])
    args.out.write_text(render(people), encoding="utf-8")
    print(f"{len(people)} contributors -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
