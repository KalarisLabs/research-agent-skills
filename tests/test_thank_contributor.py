"""tools/thank_contributor.py: the comment on a first merged pull request. No network."""

from __future__ import annotations

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import thank_contributor as tc  # noqa: E402

NOW = datetime(2026, 12, 29, tzinfo=UTC)
MERGED = "2026-12-29T10:00:00Z"


def pull(**changes):
    return {"number": 50, "merged_at": MERGED, "author_association": "CONTRIBUTOR",
            "user": {"login": "ann", "type": "User"}} | changes


def issue(number, *names, assigned=0, commented=None, prs=()):
    return {"number": number, "assignees": {"totalCount": assigned},
            "labels": {"nodes": [{"name": n} for n in (tc.STARTER, *names)]},
            "comments": {"nodes": [{"createdAt": commented}] if commented else []},
            "timelineItems": {"nodes": [{"source": {"state": s} if s else {}} for s in prs]}}


class FakeApi:
    def __init__(self, pr=None, history=(), comments=(), issues=(), closes=()):
        self.pr, self.history, self.comments = pr or pull(), list(history), list(comments)
        self.issues, self.closes, self.posted = list(issues), list(closes), []

    def __call__(self, path, body=None):
        if path == "/graphql":
            return {"data": {"repository": {"pullRequest": {"closingIssuesReferences": {"nodes": self.closes}},
                                            "issues": {"nodes": self.issues}}}}
        if body is not None:
            self.posted.append((path, body["body"]))
            return {}
        if "/pulls/" in path:
            return self.pr
        items = self.comments if "/comments" in path else self.history
        page = int(path.rsplit("=", 1)[1])
        return items[(page - 1) * 100:page * 100]


def merged(number, when):
    return {"number": number, "pull_request": {"merged_at": when}}


@pytest.mark.parametrize("changes, reason", [
    ({"merged_at": None}, "not merged"),
    ({"user": {"login": "dependabot[bot]", "type": "Bot"}}, "bot"),
    ({"user": {"login": "Kalaris-Labs", "type": "User"}}, "bot"),
    ({"user": None}, "deleted account"),
    ({"author_association": "MEMBER"}, "maintainer"),
])
def test_who_gets_nothing(changes, reason):
    assert reason in tc.skip_reason(pull(**changes), FakeApi())


def test_only_the_earliest_merged_pull_request_is_thanked():
    own = merged(50, MERGED)
    not_merged = [{"number": 3}, merged(4, None)]  # an issue, and a pull request closed without merging
    assert tc.skip_reason(pull(), FakeApi(history=[own, *not_merged])) is None
    assert "#49" in tc.skip_reason(pull(), FakeApi(history=[own, merged(49, MERGED)]))  # same second
    assert tc.skip_reason(pull(), FakeApi(history=[own, merged(40, "2026-12-29T11:00:00Z")])) is None
    old = [{"number": n} for n in range(100, 200)] + [merged(1, "2026-01-01T00:00:00Z")]
    assert "#1 " in tc.skip_reason(pull(), FakeApi(history=old))  # on the second page


@pytest.mark.parametrize("candidate, is_free", [
    (issue(1), True),
    (issue(1, assigned=1), False),
    (issue(1, "translation"), False),
    (issue(1, commented="2026-12-28T00:00:00Z"), False),
    (issue(1, commented="2026-12-01T00:00:00Z"), True),
    (issue(1, prs=["OPEN"]), False),
    (issue(1, prs=["MERGED", None]), True),
])
def test_claimed_issues_are_not_suggested(candidate, is_free):
    assert tc.free(candidate, NOW) is is_free


def test_suggests_an_issue_like_the_finished_one():
    api = FakeApi(issues=[issue(1, "website"), issue(2, "evals"), issue(3, "evals")], closes=[issue(3, "evals")])
    assert tc.next_issue(50, api, NOW) == 2
    assert tc.next_issue(50, FakeApi(), NOW) is None


def test_two_pull_requests_get_different_issues():
    api = FakeApi(issues=[issue(1), issue(2)])
    assert {tc.next_issue(50, api, NOW), tc.next_issue(51, api, NOW)} == {1, 2}


def test_graphql_errors_are_not_hidden():
    with pytest.raises(RuntimeError, match="rate limited"):
        tc.next_issue(50, lambda *_: {"errors": ["rate limited"]}, NOW)


def test_comment_never_asks_for_stars():
    text = tc.comment("ann", 50, 7)
    assert "@ann" in text and "- #7\n" in text and "/pull/50" in text and "Only if you like" in text
    assert "star" not in text.replace("starter", "").lower()
    assert "- #" not in tc.comment("ann", 50, None)


def test_posts_once_and_only_when_asked(capsys):
    api = FakeApi(issues=[issue(7)])
    assert tc.main(["50"], api) == 0
    assert api.posted == [] and "@ann" in capsys.readouterr().out
    tc.main(["50", "--post"], api)
    assert len(api.posted) == 1 and api.posted[0][0].endswith("/issues/50/comments")
    api.comments = [{"body": None}, {"body": api.posted[0][1]}]
    tc.main(["50", "--post"], api)
    assert len(api.posted) == 1
    tc.main(["50", "--post"], quiet := FakeApi(pull(merged_at=None)))
    assert quiet.posted == []


class RecentApi(FakeApi):
    """Also answers the list of closed pull requests; posting on a number in `broken` fails."""

    def __init__(self, pulls, broken=()):
        super().__init__()
        self.pulls, self.broken = pulls, broken

    def __call__(self, path, body=None):
        if "/pulls?" in path:
            page = int(path.rsplit("=", 1)[1])
            return self.pulls[(page - 1) * 100:page * 100]
        if body is not None and any(f"/issues/{n}/" in path for n in self.broken):
            raise OSError("HTTP Error 502")
        return super().__call__(path, body)


def closed(number, hours_ago, now, merged_too=True, **changes):
    when = (now - timedelta(hours=hours_ago)).isoformat()
    return pull(number=number, updated_at=when, merged_at=when if merged_too else None, **changes)


def test_recent_finds_only_merges_in_the_window_oldest_first():
    pulls = [closed(9, 1, NOW), closed(8, 2, NOW, merged_too=False), closed(7, 47, NOW), closed(6, 49, NOW)]
    pulls.insert(0, closed(5, 90, NOW) | {"updated_at": NOW.isoformat()})  # an old merge with a new comment
    assert [p["number"] for p in tc.recent(48, RecentApi(pulls), NOW)] == [7, 9]
    many = [closed(n, 1, NOW) for n in range(1, 151)]
    assert len(tc.recent(48, RecentApi(many), NOW)) == 150  # on two pages


def test_recent_posts_once_each_and_survives_a_failure(capsys):
    now = datetime.now(UTC)
    pulls = [closed(9, 1, now), closed(8, 2, now, author_association="MEMBER"), closed(7, 3, now), closed(6, 4, now)]
    api = RecentApi(pulls, broken=[7])
    assert tc.main(["--recent", "48"], api) == 0 and api.posted == []
    assert tc.main(["--recent", "48", "--post"], api) == 1  # the run is red, so a failure is seen
    assert [path.split("/")[-2] for path, _ in api.posted] == ["6", "9"]
    assert "#7: failed" in capsys.readouterr().err


@pytest.mark.parametrize("argv", [[], ["50", "--recent", "48"]])
def test_needs_a_number_or_a_window(argv):
    with pytest.raises(SystemExit):
        tc.main(argv, FakeApi())
