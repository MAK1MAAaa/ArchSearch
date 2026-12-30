"""Run experiments over tiny local fixtures, then verify and rescore frozen rankings."""

import json
import sys
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest
from api_test_app import create_test_app
from fastapi.testclient import TestClient

from archsearch import cli, env_config, evaluation, experiments
from archsearch.domain import Site
from archsearch.env_config import EnvLlmConfig
from archsearch.experiments import Dialogue, TokenPrices
from archsearch.llm import LlmManager, LlmSnapshot, LlmUnavailable, ResearchBudget
from archsearch.search import SearchHit, SearchRequest


@pytest.fixture
def source(tmp_path: Path, sample_sites: list[Site], monkeypatch: pytest.MonkeyPatch) -> Path:
    class Engine:
        def __init__(self, sites: list[Site], index: object) -> None:
            self.hits = [SearchHit(site=site, score=1, matched_fields=[]) for site in sites]

        def search(self, request: SearchRequest) -> tuple[list[SearchHit], int]:
            assert not request.enhance
            return self.hits[:1], 1

        def hybrid(
            self, request: SearchRequest, *, reranker: object | None = None,
        ) -> tuple[list[SearchHit], int]:
            assert request.mode == "semantic" and not request.enhance
            hits = self.hits[::-1] if reranker else self.hits
            return hits[:request.limit], len(hits)

    monkeypatch.setattr(evaluation, "load_corpus", lambda: sample_sites)
    monkeypatch.setattr(evaluation.SemanticIndex, "status", lambda self: (True, None))
    monkeypatch.setattr(evaluation, "SearchEngine", Engine)
    monkeypatch.setattr(experiments, "Reranker", lambda home: Mock(model_id="sha256:fixture"))
    return tmp_path / "reports/evaluation.json"


def _labels(report: dict[str, Any]) -> Path:
    path = Path(report["artifacts"]["pool"]).with_name("qrels.reviewed.json")
    labels = json.loads(Path(report["artifacts"]["qrels_template"]).read_bytes())
    labels.update(confirmed=True, assessor="Fixture")
    for item in labels["judgments"]:
        item.update(relevance=2 if item["site_id"] == "3" else 0, evidence="Fixture source.")
    evaluation.write_json(path, labels)
    return path


class SimulatedModel(LlmManager):
    def research_json(
        self, snapshot: LlmSnapshot, *, instruction: str, payload: dict[str, Any],
        budget: ResearchBudget, allow_remote: bool = False, schema: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        assert allow_remote
        budget._begin(snapshot)
        budget._record(snapshot.provider, {"usage": {"prompt_tokens": 100, "completion_tokens": 5}})
        if "searches" in payload:
            return {"supports": ["E1"], "gaps": [], "follow_up": None}
        if "evidence" in payload:
            return {"claims": [{"text": "Fixture.", "sources": ["E1"]}]}
        return {"queries": ["subquery"]}


def _dialogue(prices: TokenPrices | None = None) -> Dialogue:
    snapshot = LlmSnapshot("openai", "https://service.invalid/v1", "fixture-model", 1)
    return Dialogue(SimulatedModel(), snapshot, True, prices)


def test_extended_pool_carries_prior_judgments_and_scores_once_without_inference(
    source: Path, tmp_path: Path, sample_sites: list[Site], monkeypatch: pytest.MonkeyPatch,
) -> None:
    labels = _labels(evaluation.evaluate_corpus(tmp_path, source))
    report = evaluation.evaluate_corpus(
        tmp_path, source, labels, include=["agentic", "hybrid", "rerank", "hybrid",
                                           "decompose", "adaptive"],
        dialogue=_dialogue(TokenPrices(1, 2)),
    )
    assert report["runs_complete"] and report["comparison"] is report["metrics"] is None
    assert list(report["runs"]) == [
        f"{method}_{language}" for method in experiments.METHODS for language in ("zh", "en")
    ]
    assert report["experiment_config"]["reranker_id"] == "sha256:fixture"
    trace = report["runs"]["agentic_zh"]["queries"][0]["experiment"]
    assert trace["attempts"] == 3 and trace["answer"] == "Fixture.〔E1〕"
    assert trace["citations"][0]["site_id"] == "3"
    assert trace["rounds"][0]["queries"][1] == "subquery"
    assert "service.invalid" not in source.read_text("utf-8")
    with TestClient(create_test_app(tmp_path, sample_sites), base_url="http://localhost") as client:
        state = client.get("/api/judging").json()
        assert state["confirmed"] is False and state["comparison"] is None
        assert [x["relevance"] for x in state["queries"][0]["candidates"]] == [None, None, 2]
        assert "agentic_zh" not in json.dumps(state)
        complete = _labels(report)
        monkeypatch.setattr(evaluation, "SemanticIndex", Mock(side_effect=AssertionError))
        scored = evaluation.rescore_report(source, complete, tmp_path / "review.json")
        assert client.get("/api/judging").json()["comparison"] == scored["comparison"]
    assert scored["runs"] == report["runs"] and scored["run_sha256"] == report["run_sha256"]
    assert json.loads(source.read_bytes()) == report
    assert scored["status"] == "evaluated"
    assert len(scored["comparison"]) == 14
    for row in scored["comparison"][-2:]:
        assert row["api_cost_per_query_usd"] == pytest.approx(0.00022)
        assert row["total_api_cost_per_query_usd"] == pytest.approx(0.00033)
        run = report["runs"][f"agentic_{row['language']}"]
        for name, field in [
            ("p95_elapsed_ms", "retrieval_ms"), ("end_to_end_p95_ms", "elapsed_ms"),
        ]:
            values = sorted(item["experiment"][field] for item in run["queries"])
            assert row[name] == values[18]


def test_unknown_price_does_not_report_free_inference(source: Path, tmp_path: Path) -> None:
    report = evaluation.evaluate_corpus(
        tmp_path, source, include=["agentic"], dialogue=_dialogue(),
    )
    scored = evaluation.rescore_report(source, _labels(report), tmp_path / "scored.json")
    assert scored["comparison"][-1]["api_cost_per_query_usd"] is None
    assert scored["comparison"][-1]["total_api_cost_per_query_usd"] is None
    assert scored["comparison"][0]["api_cost_per_query_usd"] == 0


def test_failed_trial_keeps_diagnostics_and_blocks_comparison(
    source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    dialogue = _dialogue()
    monkeypatch.setattr(
        dialogue.manager, "research_json", Mock(side_effect=LlmUnavailable("fixture failure")),
    )
    report = evaluation.evaluate_corpus(tmp_path, source, include=["adaptive"], dialogue=dialogue)
    assert not report["runs_complete"] and report["comparison"] is report["metrics"] is None
    failed = report["runs"]["adaptive_en"]["queries"][0]
    assert failed["experiment"]["stop_reason"] == "model_error"
    assert failed["results"] and failed["error"] == "fixture failure"
    with pytest.raises(ValueError, match="完整"):
        evaluation.rescore_report(source, _labels(report), tmp_path / "blocked.json")


@pytest.mark.parametrize("invalid", [
    "fingerprint", "missing-language", "missing-baseline", "unknown-method",
    "wrong-source", "wrong-pool", "wrong-query", "different-corpus", "wrong-origin",
])
def test_rescore_rejects_changed_snapshot(
    source: Path, tmp_path: Path, invalid: str,
) -> None:
    report = evaluation.evaluate_corpus(tmp_path, source, include=["hybrid"])
    labels = _labels(report)
    pool_path = Path(report["artifacts"]["pool"])
    pool = json.loads(pool_path.read_bytes())
    if invalid == "fingerprint":
        report["runs"]["hybrid_zh"]["queries"][0]["results"][0]["score"] += 0.5
    elif invalid in ("missing-language", "missing-baseline", "unknown-method"):
        if invalid == "missing-language":
            del report["runs"]["hybrid_zh"]
        elif invalid == "missing-baseline":
            del report["runs"]["bm25_en"]
            del report["runs"]["bm25_zh"]
        else:
            report["experiment_config"]["methods"].append("unknown")
        report["run_sha256"] = pool["run_sha256"] = evaluation.run_fingerprint(
            report["runs"], report["experiment_config"],
        )
    elif invalid == "wrong-query":
        report["queries"][0]["query_en"] = "changed"
    elif invalid == "wrong-source":
        pool["queries"][0]["candidates"][0]["title"] = "changed"
    elif invalid == "wrong-pool":
        pool["pair_count"] += 1
    elif invalid == "different-corpus":
        report["corpus_sha256"] = pool["corpus_sha256"] = "stale"
    else:
        pool["queries"][0]["candidates"][0]["runs"] = ["bm25_en"]
    evaluation.write_json(source, report)
    evaluation.write_json(pool_path, pool)
    output = tmp_path / "blocked.json"
    with pytest.raises(ValueError):
        evaluation.rescore_report(source, labels, output)
    assert not output.exists()


def test_cli_hybrid_and_rescore_skip_model_settings(
    source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(env_config, "load_env_config", Mock(side_effect=AssertionError))
    monkeypatch.setattr(sys, "argv", [
        "archsearch", "evaluate", "--include", "hybrid", "--output", str(source),
    ])
    cli.main()
    report = json.loads(capsys.readouterr().out)
    assert len(report["runs"]) == 6
    labels = _labels(report)
    monkeypatch.setattr(evaluation, "SemanticIndex", Mock(side_effect=AssertionError))
    monkeypatch.setattr(sys, "argv", [
        "archsearch", "evaluate", "--from-report", str(source), "--qrels", str(labels),
        "--output", str(tmp_path / "scored.json"),
    ])
    cli.main()
    assert json.loads(capsys.readouterr().out)["comparison"][-1]["method"] == "hybrid"
    for protected in (source, labels, Path(report["artifacts"]["pool"])):
        before = protected.read_bytes()
        with pytest.raises(ValueError, match="覆盖"):
            evaluation.rescore_report(source, labels, protected)
        assert protected.read_bytes() == before


def test_cli_rejects_remote_without_permission_and_unpaired_prices(
    source: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    settings = EnvLlmConfig("openai", "https://service.invalid/v1", "fixture")
    monkeypatch.setattr(env_config, "load_env_config", lambda path: settings)
    monkeypatch.setattr(evaluation, "evaluate_corpus", Mock(side_effect=AssertionError))
    args = ["archsearch", "evaluate", "--include", "agentic", "--output", str(source)]
    for flags, message in [([], "允许"), (["--input-usd-per-million", "1"], "同时提供")]:
        monkeypatch.setattr(sys, "argv", [*args, *flags])
        with pytest.raises(SystemExit):
            cli.main()
        assert message in capsys.readouterr().err
    assert not source.exists()


def test_serve_selects_fixed_report_and_reuses_reviewed_labels(
    source: Path, tmp_path: Path, sample_sites: list[Site], monkeypatch: pytest.MonkeyPatch,
) -> None:
    import api_test_app
    import uvicorn

    from archsearch import api

    labels = _labels(evaluation.evaluate_corpus(tmp_path, source))
    original = labels.read_bytes()
    monkeypatch.setattr(env_config, "load_env_config", lambda path: None)
    monkeypatch.setattr(env_config, "load_modern_map_env_config", lambda path: None)
    monkeypatch.setattr(sys, "argv", [
        "archsearch", "--home", str(tmp_path), "serve", "--judging-report", "rerank.json",
    ])

    def fixture_app(home: Path, *, judging_report: str, **kwargs: Any) -> Any:
        from functools import partial

        monkeypatch.setattr(
            api_test_app, "create_app",
            partial(api_test_app.create_app, judging_report=judging_report),
        )
        return create_test_app(home, sample_sites)

    monkeypatch.setattr(api, "create_app", fixture_app)
    run = Mock()
    monkeypatch.setattr(uvicorn, "run", run)
    cli.main()
    with TestClient(run.call_args.args[0], base_url="http://localhost") as client:
        missing = client.get("/api/judging")
        assert missing.status_code == 404 and "rerank.pool.json" in missing.json()["detail"]
        custom = source.with_name("rerank.json")
        evaluation.evaluate_corpus(tmp_path, custom, include=["hybrid", "rerank"])
        state = client.get("/api/judging?report=evaluation.json").json()
        assert [row["relevance"] for row in state["queries"][0]["candidates"]] == [None, None, 2]
        assert not state["confirmed"] and labels.read_bytes() == original
        custom.rename(tmp_path / "outside.json")
        try:
            custom.symlink_to(tmp_path / "outside.json")
        except OSError:
            return  # Creating symlinks may be unavailable on Windows.
        assert client.get("/api/judging").status_code == 409


@pytest.mark.parametrize("name", [
    "", ".", "../outside.json", "/tmp/a.json", "other/a.json", r"..\a.json", r"C:\a.json",
    "C:a.json", "CON.json", "qrels.reviewed.json", "a.pool.json", "foo.json:stream.json",
])
def test_serve_rejects_invalid_report_names(
    name: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(sys, "argv", ["archsearch", "serve", "--judging-report", name])
    with pytest.raises(SystemExit):
        cli.main()
    assert "--judging-report" in capsys.readouterr().err
