"""Exercise comparisons with recorded rankings and the live offline benchmark."""

import json
from pathlib import Path

import compare_routing as routing
import pytest
import trigger_bench

RESULTS = Path(__file__).resolve().parents[1] / "benchmarks" / "results"
BM25 = RESULTS / "trigger-bm25-all-evals.json"
CLAUDE = RESULTS / "trigger-claude-sample100.json"


def subset(source, destination):
    """Select three named historical prompts, keeping both routers' recorded rows intact."""
    prompts = ("I'm getting NaNs in my epochs", "We're comparing three finetuned", "Write a job application cover")
    rows = [r for r in json.loads(source.read_bytes())["cases"] if r["prompt"].startswith(prompts)]
    assert len(rows) == 3
    positive = [r for r in rows if r["should_trigger"]]
    negative = [r for r in rows if not r["should_trigger"]]
    destination.write_text(json.dumps({
        "router": json.loads(source.read_bytes())["router"],
        "cases": rows,
        "hit@1": sum(r["rank"] == 1 for r in positive) / len(positive),
        "hit@3": sum(r["skill"] in r["top"] for r in positive) / len(positive),
        "false_trigger": sum(r["rank"] == 1 for r in negative) / len(negative),
    }), encoding="utf-8")
    return destination


def test_offsetting_changes_and_near_miss(tmp_path, capsys):
    a = subset(BM25, tmp_path / "a.json")
    b = subset(CLAUDE, tmp_path / "b.json")
    out = tmp_path / "new" / "report.json"
    assert routing.main([str(a), str(b), "--json", str(out), "--limit", "1", "--fail-on-regression"]) == 1
    text = capsys.readouterr().out
    assert "LOSS hit@1 nemo-evaluator-sdk" in text and "2 more" in text
    result = json.loads(out.read_bytes())
    assert result["metrics"]["hit@1"] == dict(total=2, before=1, after=1, wins=1, losses=1)
    assert result["metrics"]["hit@3"]["wins"] == 1
    assert result["metrics"]["false_trigger"]["wins"] == 1
    assert result["by_skill"]["cover-letter-to-editor"]["false_trigger"]["wins"] == 1
    assert routing.compare(b, a)["metrics"]["false_trigger"]["losses"] == 1
    gain = next(r for r in result["changes"] if r["skill"] == "neurokit2")
    assert gain["before"]["rank"] == 4 and gain["after"]["rank"] == 1
    assert gain["wins"] == ["hit@1", "hit@3"]
    assert routing.main([str(a), str(b)]) == 0


def test_archived_reports_and_order(tmp_path):
    data = json.loads(BM25.read_bytes())
    data["cases"].reverse()
    path = tmp_path / "reverse.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    result = routing.compare(BM25, path)
    assert result["paired"] == len(data["cases"])
    assert result["changes"] == [] and result["catalog"] == "unknown"
    with pytest.raises(ValueError, match="fingerprints"):
        routing.compare(BM25, path, same_catalog=True)
    with pytest.raises(ValueError, match="case mismatch"):
        routing.compare(BM25, CLAUDE)


def test_live_report_and_output_safety(tmp_path, capsys):
    path = tmp_path / "live.json"
    assert trigger_bench.main(["--limit", "1", "--json", str(path)]) == 0
    original = path.read_bytes()
    args = [str(path), str(path), "--same-catalog", "--fail-on-regression"]
    assert routing.main(args) == 0
    assert "n/a" in capsys.readouterr().out
    with pytest.raises(SystemExit) as exc:
        routing.main([*args, "--json", str(path)])
    assert exc.value.code == 2
    assert path.read_bytes() == original


def test_rank_limit_is_specific_to_bm25():
    # Exercise the parser boundary only. Never use this edited row to compute a score.
    row = next(r for r in json.loads(BM25.read_bytes())["cases"] if r["rank"] == 5)
    row["rank"] += 1
    with pytest.raises(ValueError, match="exceeds five"):
        routing.validate_case(row, "bm25")
    routing.validate_case(row, "claude")


@pytest.mark.parametrize(("damage", "error"), [
    (lambda d: d["cases"].append(d["cases"][0]), "duplicate"),
    (lambda d: d["cases"].clear(), "nonempty"),
    (lambda d: d["cases"][0].pop("rank"), "explicit rank"),
    (lambda d: d["cases"][0].update(rank=True), "positive integer"),
    (lambda d: d["cases"][0].update(top=[]), "conflicts"),
    (lambda d: d["cases"][0].update(should_trigger=1), "boolean"),
    (lambda d: d.update(false_trigger=float("nan")), "false_trigger"),
    (lambda d: d.pop("hit@1"), "hit@1"),
    (lambda d: d.update(catalog_sha256=""), "catalog_sha256"),
])
def test_invalid_input(tmp_path, damage, error):
    data = json.loads(BM25.read_bytes())
    damage(data)
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        routing.compare(path, BM25)
