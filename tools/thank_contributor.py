"""Thank someone on their first merged pull request and suggest a free starter issue.

Prints the comment. With --post it also adds the comment to the pull request, once. Bots, maintainers and people who
already had a pull request merged get nothing. A starter issue is free when nobody is assigned, nobody commented in the
last 14 days and no open pull request mentions it.

.github/workflows/thank-contributor.yml runs this every few hours with --recent.

Usage:
    uv run tools/thank_contributor.py 2187          # preview; needs GITHUB_TOKEN
    uv run tools/thank_contributor.py 2187 --post   # comment on the pull request
    uv run tools/thank_contributor.py --recent 48   # every pull request merged in the last 48 hours
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_contributors import NOT_PEOPLE  # noqa: E402
from common import REPO_SLUG, REPO_URL  # noqa: E402

API = "https://api.github.com"
MARKER = "<!-- thank-first-contributor -->"
TEAM = {"OWNER", "MEMBER", "COLLABORATOR"}
STARTER = "good first issue"
NEEDS_AN_EXPERT = {"translation", "domain-expert"}  # not everyone can do these
CLAIM_DAYS = 14  # CONTRIBUTING.md: after 14 quiet days someone else may take an issue
STARTER_LIST = f"{REPO_URL}/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22"

QUERY = """
query($owner: String!, $name: String!, $pr: Int!) {
  repository(owner: $owner, name: $name) {
    pullRequest(number: $pr) {
      closingIssuesReferences(first: 10) { nodes { number labels(first: 20) { nodes { name } } } }
    }
    issues(first: 100, states: OPEN, labels: ["good first issue"], orderBy: {field: CREATED_AT, direction: ASC}) {
      nodes {
        number
        assignees { totalCount }
        labels(first: 20) { nodes { name } }
        comments(last: 1) { nodes { createdAt } }
        timelineItems(last: 50, itemTypes: [CROSS_REFERENCED_EVENT]) {
          nodes { ... on CrossReferencedEvent { source { ... on PullRequest { state } } } }
        }
      }
    }
  }
}
"""

Call = Callable[..., Any]


def call(path: str, body: dict[str, Any] | None = None) -> Any:
    """GET an API path, or POST when there is a body."""
    headers = {"User-Agent": "research-agent-skills-thanks", "Accept": "application/vnd.github+json"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    data = None if body is None else json.dumps(body).encode()
    with urllib.request.urlopen(urllib.request.Request(API + path, data=data, headers=headers), timeout=30) as r:
        return json.load(r)


def pages(path: str, api: Call) -> list[dict[str, Any]]:
    """Every item of a paged list."""
    items: list[dict[str, Any]] = []
    page = 1
    while True:
        batch = api(f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
        items += batch
        if len(batch) < 100:
            return items
        page += 1


def skip_reason(pull: dict[str, Any], api: Call) -> str | None:
    """Why this pull request gets no comment, or None if it is a person's first merged one."""
    user = pull.get("user") or {}
    login = user.get("login", "")
    if not pull.get("merged_at"):
        return "not merged"
    if user.get("type") != "User" or login.lower() in NOT_PEOPLE:
        return "the author is a bot or a deleted account"
    if pull.get("author_association") in TEAM:
        return "the author is a maintainer"
    for item in pages(f"/repos/{REPO_SLUG}/issues?state=closed&creator={quote(login)}", api):
        merged = (item.get("pull_request") or {}).get("merged_at")
        # Comparing times, not counting, thanks a person once even when two pull requests merge together.
        if merged and (merged, item["number"]) < (pull["merged_at"], pull["number"]):
            return f"#{item['number']} was merged earlier"
    return None


def labels(issue: dict[str, Any]) -> set[str]:
    """Label names of a GraphQL issue."""
    return {node["name"] for node in issue["labels"]["nodes"]}


def free(issue: dict[str, Any], now: datetime) -> bool:
    """Nobody appears to be working on the issue."""
    if issue["assignees"]["totalCount"] or labels(issue) & NEEDS_AN_EXPERT:
        return False
    if any((event.get("source") or {}).get("state") == "OPEN" for event in issue["timelineItems"]["nodes"]):
        return False
    return all(datetime.fromisoformat(c["createdAt"]) < now - timedelta(days=CLAIM_DAYS)
               for c in issue["comments"]["nodes"])


def next_issue(number: int, api: Call, now: datetime) -> int | None:
    """A free starter issue, close to the finished one if possible. Varies by pull request, so people do not collide."""
    owner, name = REPO_SLUG.split("/")
    reply = api("/graphql", {"query": QUERY, "variables": {"owner": owner, "name": name, "pr": number}})
    if reply.get("errors"):
        raise RuntimeError(f"GitHub GraphQL error: {reply['errors']}")
    repo = reply["data"]["repository"]
    done = repo["pullRequest"]["closingIssuesReferences"]["nodes"]
    finished = {issue["number"] for issue in done}
    topics = {name for issue in done for name in labels(issue) if name != STARTER and not name.startswith("size:")}
    open_issues = [i for i in repo["issues"]["nodes"] if i["number"] not in finished and free(i, now)]
    if not open_issues:
        return None
    best = max(len(labels(i) & topics) for i in open_issues)
    closest = [i["number"] for i in open_issues if len(labels(i) & topics) == best]
    return closest[number % len(closest)]


def comment(login: str, number: int, issue: int | None) -> str:
    """The comment. It quotes no title or text that a contributor wrote."""
    if issue:
        more = ("**Want to do another?** This one looks free:\n\n"
                f"- #{issue}\n\nOr pick any [starter issue]({STARTER_LIST}).")
    else:
        more = f"**Want to do another?** Pick any [starter issue]({STARTER_LIST})."
    return f"""{MARKER}
Thank you, @{login}! Your first pull request here is merged, and your picture will join the contributors in the README.

{more} Comment on the issue to say you are taking it.

**Want to share it?** Only if you like. Here is a line you can change:

> My first pull request to Research Agent Skills, an open-source library of agent skills for research, was merged: \
{REPO_URL}/pull/{number}

We sometimes thank contributors on social media. If we may name you, reply with the handle to use. No reply means no.

<sub>This is an automatic message, sent once. A maintainer reads the replies.</sub>
"""


def recent(hours: int, api: Call, now: datetime) -> list[dict[str, Any]]:
    """Pull requests merged into main in the last `hours`, oldest first."""
    since = now - timedelta(hours=hours)
    path = f"/repos/{REPO_SLUG}/pulls?state=closed&base=main&sort=updated&direction=desc&per_page=100"
    found: list[dict[str, Any]] = []
    page = 1
    while True:
        batch = api(f"{path}&page={page}")
        found += [p for p in batch if p["merged_at"] and datetime.fromisoformat(p["merged_at"]) >= since]
        # A merge also updates the pull request, so everything after an older update was merged earlier.
        if len(batch) < 100 or datetime.fromisoformat(batch[-1]["updated_at"]) < since:
            return sorted(found, key=lambda p: (p["merged_at"], p["number"]))
        page += 1


def thank(pull: dict[str, Any], post: bool, api: Call, now: datetime) -> None:
    """Print the comment for one pull request, and add it if `post`."""
    number = pull["number"]
    if reason := skip_reason(pull, api):
        print(f"#{number}: no comment: {reason}")
        return
    thread = f"/repos/{REPO_SLUG}/issues/{number}/comments"
    if post and any(MARKER in (c.get("body") or "") for c in pages(thread, api)):
        print(f"#{number}: no comment: already thanked")
        return
    text = comment(pull["user"]["login"], number, next_issue(number, api, now))
    print(f"#{number}:\n{text}")
    if post:
        api(thread, {"body": text})


def main(argv: list[str] | None = None, api: Call = call) -> int:
    """Run the command-line interface."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    which = ap.add_mutually_exclusive_group(required=True)
    which.add_argument("number", type=int, nargs="?", help="pull request number")
    which.add_argument("--recent", type=int, metavar="HOURS", help="every pull request merged in the last HOURS hours")
    ap.add_argument("--post", action="store_true", help="add the comment to the pull request")
    args = ap.parse_args(argv)
    now = datetime.now(UTC)
    if args.recent is None:
        thank(api(f"/repos/{REPO_SLUG}/pulls/{args.number}"), args.post, api, now)
        return 0
    failed = False
    for pull in recent(args.recent, api, now):
        try:
            thank(pull, args.post, api, now)
        except (OSError, RuntimeError) as err:  # one failure must not stop the thanks for the others
            print(f"#{pull['number']}: failed: {err}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
