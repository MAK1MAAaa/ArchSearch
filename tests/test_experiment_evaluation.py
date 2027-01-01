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

        def search_expanded(
            self, request: SearchRequest, queries: list[str], *, hybrid: bool = False,
            reranker: object | None = None,
        ) -> tuple[list[SearchHit], int]:
            assert len(queries) == 2 and queries[0] == request.query
            assert queries[1].startswith(("site ", "地点 "))
            if hybrid:
                # Expanding a Hybrid query changes its order, not the filtered corpus.
                hits = [self.hits[2], self.hits[0], self.hits[1]]
                return hits[::-1] if reranker else hits, len(hits)
            assert reranker is None
            index = 0 if request.mode == "bm25" else 1
            return [self.hits[index]], 1

    monkeypatch.setattr(evaluation, "load_corpus", lambda: sample_sites)
    monkeypatch.setattr(evaluation.SemanticIndex, "status", lambda self: (True, None))
    monkeypatch.setattr(evaluation, "SearchEngine", Engine)
    model = Mock(model_id="sha256:fixture")
    model.scores.side_effect = lambda query, documents: list(range(len(documents)))
    monkeypatch.setattr(experiments, "Reranker", lambda home: model)
    return tmp_path / "reports/evaluation.json"


def _labels(report: dict[str, Any]) -> Path:
    path = Path(report["artifacts"]["pool"]).with_name("qrels.reviewed.json")
    labels = json.loads(Path(report["artifacts"]["qrels_template"]).read_bytes())
    labels.update(confirmed=True, assessor="Fixture")
    for item in labels["judgments"]:
        item.update(relevance=2 if item["site_id"] == "3" else 0, evidence="Fixture source.")
    evaluation.write_json(path, labels)
    return path


@pytest.fixture
def heldout(tmp_path: Path) -> Path:
    path = tmp_path / "heldout.json"
    evaluation.write_json(path, {"queries": [
        {"id": f"t{n:02}", "query_zh": f"遗址 {n}", "query_en": f"Site {n}", "topic": "地点"}
        for n in range(1, 41)
    ]})
    return path


def _expansions(queries: Path | None = None) -> dict[str, Any]:
    pairs = evaluation.load_queries() if queries is None else evaluation.load_queries(queries)
    return {
        "query_contract_sha256": evaluation.query_contract_hash(pairs),
        "generator": "fixture",
        "queries": [
            {"id": p.id, "zh_to_en": f"site {p.id}", "en_to_zh": f"地点 {p.id}"}
            for p in reversed(pairs)
        ],
    }


def test_cli_frozen_translations_pair_by_id_and_rescore_without_translation_file(
    source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    translation_file = tmp_path / "translations.json"
    evaluation.write_json(translation_file, _expansions())
    monkeypatch.setattr(env_config, "load_env_config", Mock(side_effect=AssertionError))
    monkeypatch.setattr(sys, "argv", [
        "archsearch", "evaluate", "--expansions", str(translation_file), "--output", str(source),
    ])
    cli.main()
    report = json.loads(capsys.readouterr().out)
    assert report["runs_complete"] and report["metrics"] is report["comparison"] is None
    assert report["experiment_config"]["methods"] == [
        "bm25", "semantic", "hybrid", "bm25_xlang", "semantic_xlang", "hybrid_xlang",
    ]
    assert len(report["runs"]) == 12
    for language, prefix in (("zh", "site"), ("en", "地点")):
        for method, site_id in (("bm25", "3"), ("semantic", "1"), ("hybrid", "2")):
            base = report["runs"][f"{method}_{language}"]["queries"]
            expanded = report["runs"][f"{method}_xlang_{language}"]["queries"]
            for original, row in zip(base, expanded, strict=True):
                assert "translation" not in original.get("experiment", {})
                assert row["query"] == original["query"]
                assert row["experiment"]["translation"] == f"{prefix} {original['query_id']}"
                assert row["results"][0]["site_id"] == site_id
    labels = _labels(report)
    translation_file.unlink()
    monkeypatch.setattr(evaluation, "SemanticIndex", Mock(side_effect=AssertionError))
    scored = evaluation.rescore_report(source, labels, tmp_path / "scored.json")
    assert scored["runs"] == report["runs"] and len(scored["comparison"]) == 12
    assert scored["metrics"]["bm25_xlang_en"]["recall_at_5"] == 1
    assert scored["metrics"]["semantic_xlang_en"]["recall_at_5"] == 0
    assert scored["metrics"]["hybrid_xlang_en"]["ndcg_at_10"] == pytest.approx(0.63092975)


def test_cli_zh_rerank_ablation_runs_both_factors_and_rescores_offline(
    source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = tmp_path / "translations.json"
    evaluation.write_json(path, _expansions())
    monkeypatch.setattr(env_config, "load_env_config", Mock(side_effect=AssertionError))
    args = ["archsearch", "evaluate", "--zh-rerank-ablation", "--output", str(source)]
    monkeypatch.setattr(sys, "argv", args)
    with pytest.raises(SystemExit):
        cli.main()
    assert "--expansions" in capsys.readouterr().err
    monkeypatch.setattr(sys, "argv", [*args, "--expansions", str(path), "--include", "rerank"])
    cli.main()
    report = json.loads(capsys.readouterr().out)
    runs = report["runs"]
    assert report["runs_complete"] and len(runs) == 18
    assert report["metrics"] is report["comparison"] is None
    assert report["experiment_config"]["zh_rerank_ablation"] is True
    for method, first in (("hybrid", "2"), ("rerank", "1")):
        for row in runs[f"{method}_zh_only_zh"]["queries"]:
            trace = row["experiment"]
            assert trace["translation"] == f"site {row['query_id']}"
            assert row["results"][0]["site_id"] == first
            assert ("reranker_id" in trace) == (method == "rerank")
        for plain, policy in zip(
            runs[f"{method}_en"]["queries"], runs[f"{method}_zh_only_en"]["queries"], strict=True,
        ):
            assert "translation" not in policy["experiment"]
            assert policy["results"] == plain["results"]
            assert policy["experiment"].get("reranker_id") == plain["experiment"].get("reranker_id")
    labels = _labels(report)
    path.unlink()
    monkeypatch.setattr(evaluation, "SemanticIndex", Mock(side_effect=AssertionError))
    scored = evaluation.rescore_report(source, labels, tmp_path / "scored.json")
    assert scored["runs"] == runs and len(scored["comparison"]) == 18
    monkeypatch.setattr(sys, "argv", [*args, "--from-report", str(source), "--qrels", str(labels)])
    with pytest.raises(SystemExit):
        cli.main()
    assert "离线复算" in capsys.readouterr().err


@pytest.mark.parametrize("change", ["english", "chinese", "model", "policy", "order"])
def test_zh_rerank_ablation_rejects_inconsistent_trace_even_after_rehash(
    source: Path, tmp_path: Path, change: str,
) -> None:
    path = tmp_path / "translations.json"
    evaluation.write_json(path, _expansions())
    report = evaluation.evaluate_corpus(tmp_path, source, expansions=path, zh_rerank_ablation=True)
    pool_path = Path(report["artifacts"]["pool"])
    pool = json.loads(pool_path.read_bytes())
    runs, config = report["runs"], report["experiment_config"]
    if change == "english":
        runs["rerank_zh_only_en"]["queries"][0]["experiment"]["translation"] = "地点 q01"
    elif change == "chinese":
        del runs["hybrid_zh_only_zh"]["queries"][0]["experiment"]["translation"]
    elif change == "model":
        runs["rerank_zh_only_zh"]["queries"][0]["experiment"]["reranker_id"] = "sha256:other"
    elif change == "order":
        hits = runs["rerank_zh_only_en"]["queries"][0]["results"]
        hits[0]["site_id"], hits[1]["site_id"] = hits[1]["site_id"], hits[0]["site_id"]
    else:
        del config["zh_rerank_ablation"]
    report["run_sha256"] = pool["run_sha256"] = evaluation.run_fingerprint(runs, config)
    evaluation.write_json(source, report)
    evaluation.write_json(pool_path, pool)
    with pytest.raises(ValueError, match="冻结译文|重排模型|评测组|排名不一致"):
        evaluation.rescore_report(source, _labels(report), tmp_path / "invalid.json")


def test_inconsistent_english_control_preserves_diagnostics_without_scoring(
    source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = tmp_path / "translations.json"
    evaluation.write_json(path, _expansions())
    labels = _labels(evaluation.evaluate_corpus(tmp_path, source, expansions=path))
    original = experiments.Experiments.run

    def run(self: Any, request: SearchRequest, method: str, **kwargs: Any) -> experiments.Trial:
        trial = original(self, request, method, **kwargs)
        if method == "hybrid_zh_only" and kwargs["translation"] is None:
            trial.hits.reverse()
        return trial

    monkeypatch.setattr(experiments.Experiments, "run", run)
    report = evaluation.evaluate_corpus(
        tmp_path, source, labels, expansions=path, zh_rerank_ablation=True,
    )
    assert not report["runs_complete"] and report["metrics"] is report["comparison"] is None
    assert "hybrid_zh_only_en" in report["metric_gate_reasons"][-1]
    assert report["runs"]["hybrid_zh_only_en"]["queries"][0]["results"]


def test_rerank_warmup_failure_blocks_both_arms_without_silent_fallback(
    source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = tmp_path / "translations.json"
    evaluation.write_json(path, _expansions())
    original = experiments.Experiments.run

    def run(self: Any, request: SearchRequest, method: str, **kwargs: Any) -> Any:
        if method in experiments.RERANK_METHODS:
            assert request.query == evaluation.WARMUP_QUERY
            raise evaluation.IndexUnavailable("missing reranker")
        return original(self, request, method, **kwargs)

    monkeypatch.setattr(experiments.Experiments, "run", run)
    report = evaluation.evaluate_corpus(tmp_path, source, expansions=path, zh_rerank_ablation=True)
    assert not report["runs_complete"] and report["comparison"] is None
    for name, group in report["runs"].items():
        if name.startswith("rerank"):
            assert all(row["error"] == "missing reranker" for row in group["queries"])
        else:
            assert not group["failed_queries"]


@pytest.mark.parametrize("broken", ["contract", "missing", "duplicate", "language", "blank"])
def test_invalid_expansions_rejected_before_retrieval(
    broken: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    data = _expansions()
    rows = data["queries"]
    if broken == "contract":
        data["query_contract_sha256"] = "stale"
    elif broken == "missing":
        rows.pop()
    elif broken == "duplicate":
        rows[0] = rows[1]
    elif broken == "language":
        rows[0]["en_to_zh"] = "only English"
    else:
        rows[0]["zh_to_en"] = " "
    path = tmp_path / "translations.json"
    evaluation.write_json(path, data)
    monkeypatch.setattr(evaluation, "load_corpus", Mock(side_effect=AssertionError))
    with pytest.raises(ValueError, match="跨语言"):
        evaluation.evaluate_corpus(tmp_path, tmp_path / "report.json", expansions=path)


def test_translation_trace_must_match_frozen_input_even_after_rehash(
    source: Path, tmp_path: Path,
) -> None:
    path = tmp_path / "translations.json"
    evaluation.write_json(path, _expansions())
    report = evaluation.evaluate_corpus(tmp_path, source, expansions=path)
    labels = _labels(report)
    pool_path = Path(report["artifacts"]["pool"])
    pool = json.loads(pool_path.read_bytes())
    row = report["runs"]["hybrid_xlang_en"]["queries"][0]
    row["experiment"]["translation"] = "另一条译文"
    report["run_sha256"] = pool["run_sha256"] = evaluation.run_fingerprint(
        report["runs"], report["experiment_config"],
    )
    evaluation.write_json(source, report)
    evaluation.write_json(pool_path, pool)
    with pytest.raises(ValueError, match="冻结译文"):
        evaluation.rescore_report(source, labels, tmp_path / "invalid.json")


class SimulatedModel(LlmManager):
    def research_json(
        self, snapshot: LlmSnapshot, *, instruction: str, payload: dict[str, Any],
        budget: ResearchBudget, allow_remote: bool = False, schema: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        assert allow_remote
        budget._begin(snapshot)
        budget._record(snapshot.provider, {"usage": {"prompt_tokens": 100, "completion_tokens": 5}})
        if budget.phase == "verification":
            return {"supports": [payload["evidence"][0]["id"]], "gaps": [], "follow_up": None}
        if budget.phase == "generation":
            return {"claims": [{"text": "Fixture.", "sources": [payload["evidence"][0]["id"]]}]}
        if budget.phase == "attribution":
            return {"accepted": [1]}
        return {"queries": ["subquery"]}


def _dialogue(prices: TokenPrices | None = None) -> Dialogue:
    snapshot = LlmSnapshot("openai", "https://service.invalid/v1", "fixture-model", 1)
    return Dialogue(SimulatedModel(), snapshot, True, prices)


def test_heldout_queries_reject_truncation_and_duplicate_ids(heldout: Path) -> None:
    data = json.loads(heldout.read_bytes())
    data["queries"].pop()
    evaluation.write_json(heldout, data)
    with pytest.raises(ValueError, match="20或40"):
        evaluation.load_queries(heldout)
    data["queries"].append(data["queries"][0])
    evaluation.write_json(heldout, data)
    with pytest.raises(ValueError, match="ID重复"):
        evaluation.load_queries(heldout)


def test_heldout_v5_ablation_keeps_its_own_review_and_rescore_contract(
    source: Path, tmp_path: Path, heldout: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    from archsearch.answer_review import make_template

    dev = tmp_path / "dev/reports/evaluation.json"
    dev_labels = _labels(evaluation.evaluate_corpus(tmp_path, dev))
    translations = tmp_path / "translations.json"
    evaluation.write_json(translations, _expansions(heldout))
    report = evaluation.evaluate_corpus(
        tmp_path, source, queries=heldout, dialogue=_dialogue(),
        expansions=translations, v5_ablation=True,
    )
    assert report["runs_complete"] and len(report["runs"]) == 32
    assert all(len(run["queries"]) == 40 for run in report["runs"].values())
    assert report["metrics"] is report["comparison"] is None
    review = make_template(report)
    assert len(review["reviews"]) == 80 and review["metrics"] is None
    labels = _labels(report)
    scored = tmp_path / "scored.json"
    monkeypatch.setattr(evaluation, "SemanticIndex", Mock(side_effect=AssertionError))
    with pytest.raises(ValueError, match="查询不匹配"):
        evaluation.rescore_report(source, labels, scored)
    with pytest.raises(ValueError, match="契约校验和不匹配"):
        evaluation.rescore_report(source, dev_labels, scored, heldout)
    monkeypatch.setattr(sys, "argv", [
        "archsearch", "evaluate", "--from-report", str(source), "--queries", str(heldout),
        "--qrels", str(labels), "--output", str(scored),
    ])
    cli.main()
    result = json.loads(scored.read_bytes())
    assert result["runs"] == report["runs"]
    assert {row["evaluated_queries"] for row in result["comparison"]} == {40}


def _assert_answer_costs(row: dict[str, Any], run: dict[str, Any]) -> None:
    traces = [item["experiment"] for item in run["queries"]]
    if row["language"] == "en":
        # These sites lack q02's linked conditions. Only the second passage fits q03.
        refusal, supported = traces[1:3]
        assert refusal["attempts"] == 0 and not refusal["calls"] and refusal["gaps"]
        assert refusal["answer"] is None and not refusal["citations"]
        assert not refusal["rounds"][-1]["verified_ids"]
        if row["method"] == "agentic_single":
            assert len(refusal["rounds"]) == 1 and refusal["stop_reason"] == "single_round"
        else:
            first, second = refusal["rounds"]
            assert first["decision"] == "follow_up" and first["gaps"]
            assert second["decision"] == "no_new_evidence"
        assert supported["rounds"][0]["verified_ids"] == ["E2"]
        assert supported["answer"] == "Fixture.〔E2〕"
    phases = [call["phase"] for trace in traces for call in trace["calls"]]
    per_call = 0.00011 / len(traces)
    assert row["api_cost_per_query_usd"] == pytest.approx(per_call * phases.count("verification"))
    assert row["total_api_cost_per_query_usd"] == pytest.approx(per_call * len(phases))


@pytest.mark.parametrize("option, groups", [("--v4-ablation", 26), ("--v5-ablation", 32)])
def test_cli_dialogue_ablation_preserves_controls_and_counts_only_planned_calls(
    source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str], option: str, groups: int,
) -> None:
    path = tmp_path / "translations.json"
    evaluation.write_json(path, _expansions())
    settings = EnvLlmConfig("openai", "https://service.invalid/v1", "fixture")
    monkeypatch.setattr(env_config, "load_env_config", lambda path: settings)
    monkeypatch.setattr(LlmManager, "research_json", SimulatedModel.research_json)
    args = ["archsearch", "evaluate", option, "--output", str(source)]
    for flags, message in [([], "--expansions"), (["--expansions", str(path)], "允许")]:
        monkeypatch.setattr(sys, "argv", [*args, *flags])
        with pytest.raises(SystemExit):
            cli.main()
        assert message in capsys.readouterr().err
    monkeypatch.setattr(sys, "argv", [
        *args, "--expansions", str(path), "--allow-remote",
        "--input-usd-per-million", "1", "--output-usd-per-million", "2",
    ])
    cli.main()
    report = json.loads(capsys.readouterr().out)
    config, runs = report["experiment_config"], report["runs"]
    assert config["v4_ablation"] and config["zh_rerank_ablation"]
    assert config["v4_routing"] == "structure-v1"
    assert len(runs) == groups and report["runs_complete"]
    assert report["metrics"] is report["comparison"] is None
    for language in ("zh", "en"):
        for mode, base in (("adaptive", "hybrid"), ("adaptive_v3", "rerank_zh_only")):
            group = runs[f"{mode}_{language}"]
            assert 0 < group["stop_reasons"]["direct"] < 20
            assert group["route_reasons"]["single_intent"] == group["stop_reasons"]["direct"]
            direct, split = group["queries"][:2]
            assert direct["experiment"]["calls"] == []
            assert [x["site_id"] for x in direct["results"]] == [
                x["site_id"] for x in runs[f"{base}_{language}"]["queries"][0]["results"]
            ]
            assert split["experiment"]["attempts"] == 1
            assert len(split["experiment"]["rounds"][0]["queries"]) > 1
        for method in ("adaptive_v3", "decompose_v3"):
            trace = runs[f"{method}_{language}"]["queries"][0]["experiment"]
            assert trace["reranker_id"] == "sha256:fixture"
            assert trace.get("translation") == ("site q01" if language == "zh" else None)
        if option == "--v5-ablation":
            assert config["v5_ablation"] and config["v5_policy"] == "verify-first-v1"
            assert config["methods"][-3:] == ["joint_v3", "agentic_single", "agentic"]
            ref = runs[f"rerank_zh_only_{language}"]["queries"][0]
            for method in ("joint_v3", "agentic_single", "agentic"):
                first = runs[f"{method}_{language}"]["queries"][0]
                trace = first["experiment"]
                assert trace["reranker_id"] == "sha256:fixture"
                assert trace.get("translation") == ("site q01" if language == "zh" else None)
                assert [x["site_id"] for x in first["results"]] == [
                    x["site_id"] for x in ref["results"]
                ]
                if method == "joint_v3":
                    assert trace["route_reason"] == "single_intent" and not trace["calls"]
                else:
                    assert trace["calls"][0]["phase"] == "verification"
                    assert len(trace["rounds"]) == 1
                    assert trace["rounds"][0]["queries"] == [first["query"]]
    labels = _labels(report)
    path.unlink()
    monkeypatch.setattr(env_config, "load_env_config", Mock(side_effect=AssertionError))
    monkeypatch.setattr(sys, "argv", [*args, "--from-report", str(source), "--qrels", str(labels)])
    with pytest.raises(SystemExit):
        cli.main()
    assert "离线复算" in capsys.readouterr().err
    scored = evaluation.rescore_report(source, labels, tmp_path / "scored.json")
    assert len(scored["comparison"]) == groups
    for row in scored["comparison"]:
        if row["method"] in ("adaptive", "decompose", "adaptive_v3", "decompose_v3", "joint_v3"):
            group = runs[f"{row['method']}_{row['language']}"]
            fraction = group["stop_reasons"]["decomposed"] / 20
            assert row["api_cost_per_query_usd"] == pytest.approx(0.00011 * fraction)
        elif row["method"] in ("agentic", "agentic_single"):
            _assert_answer_costs(row, runs[f"{row['method']}_{row['language']}"])
            assert row["end_to_end_p95_ms"] >= row["p95_elapsed_ms"]


@pytest.mark.parametrize("change", ["attempts", "order", "route", "version"])
def test_v4_rescore_rejects_inconsistent_direct_routes(
    source: Path, tmp_path: Path, change: str,
) -> None:
    path = tmp_path / "translations.json"
    evaluation.write_json(path, _expansions())
    report = evaluation.evaluate_corpus(
        tmp_path, source, dialogue=_dialogue(), expansions=path, v4_ablation=True,
    )
    labels = _labels(report)
    pool_path = Path(report["artifacts"]["pool"])
    pool = json.loads(pool_path.read_bytes())
    runs, config = report["runs"], report["experiment_config"]
    row = runs["adaptive_v3_zh"]["queries"][0]
    if change == "attempts":
        row["experiment"]["attempts"] = 1
    elif change == "order":
        a, b = row["results"][:2]
        a["site_id"], b["site_id"] = b["site_id"], a["site_id"]
    elif change == "route":
        row["experiment"]["route_reason"] = "comparison"
    else:
        del config["v4_routing"]
    report["run_sha256"] = pool["run_sha256"] = evaluation.run_fingerprint(runs, config)
    evaluation.write_json(source, report)
    evaluation.write_json(pool_path, pool)
    with pytest.raises(ValueError, match="单意图|直接检索排名|路由记录|V4 消融配置"):
        evaluation.rescore_report(source, labels, tmp_path / "invalid.json")


@pytest.mark.parametrize("change", ["translation", "reranker", "order", "rounds", "gap", "policy"])
def test_v5_rescore_rejects_conflicting_controls_even_after_rehash(
    source: Path, tmp_path: Path, change: str,
) -> None:
    path = tmp_path / "translations.json"
    evaluation.write_json(path, _expansions())
    report = evaluation.evaluate_corpus(
        tmp_path, source, include=["agentic"], dialogue=_dialogue(), expansions=path,
        v5_ablation=True,
    )
    labels = _labels(report)
    pool_path = Path(report["artifacts"]["pool"])
    pool = json.loads(pool_path.read_bytes())
    runs, config = report["runs"], report["experiment_config"]
    row = runs["agentic_single_en"]["queries"][0]
    if change == "translation":
        row["experiment"]["translation"] = "地点 q01"
    elif change == "reranker":
        runs["joint_v3_zh"]["queries"][0]["experiment"]["reranker_id"] = "sha256:other"
    elif change == "order":
        a, b = row["results"][:2]
        a["site_id"], b["site_id"] = b["site_id"], a["site_id"]
    elif change == "rounds":
        row["experiment"]["rounds"] *= 2
    elif change == "gap":
        rounds = runs["agentic_zh"]["queries"][0]["experiment"]["rounds"]
        rounds[0].update(gaps=[], decision="follow_up")
        rounds.append({**rounds[0], "queries": ["extra"]})
    else:
        del config["v5_policy"]
    report["run_sha256"] = pool["run_sha256"] = evaluation.run_fingerprint(runs, config)
    evaluation.write_json(source, report)
    evaluation.write_json(pool_path, pool)
    with pytest.raises(ValueError, match="冻结译文|重排模型|单轮检索|核验轮数|证据缺口|V5 消融"):
        evaluation.rescore_report(source, labels, tmp_path / "invalid.json")


@pytest.mark.parametrize("change", [
    "missing-audit", "missing-generation", "phase-order", "over-budget", "budget-config",
    "missing-citation", "unverified", "source", "extra-sentence",
])
def test_v5_answer_integrity_survives_rehash(source: Path, tmp_path: Path, change: str) -> None:
    report = evaluation.evaluate_corpus(tmp_path, source, include=["agentic"], dialogue=_dialogue())
    labels = _labels(report)
    pool_path = Path(report["artifacts"]["pool"])
    pool = json.loads(pool_path.read_bytes())
    runs, config = report["runs"], report["experiment_config"]
    trace = runs["agentic_en"]["queries"][0]["experiment"]
    calls = trace["calls"]
    if change == "missing-audit":
        calls.pop()
    elif change == "missing-generation":
        calls.pop(1)
    elif change == "phase-order":
        calls[1], calls[2] = calls[2], calls[1]
    elif change == "over-budget":
        calls.extend([calls[-1]] * 3)
    elif change == "budget-config":
        config["dialogue"]["max_attempts"] += 1
    elif change == "missing-citation":
        trace["citations"].clear()
    elif change == "unverified":
        trace["rounds"][-1]["verified_ids"] = ["E2"]
    elif change == "source":
        trace["citations"][0]["excerpt"] = "An unrelated excerpt."
    else:
        trace["answer"] += "\nUncited claim."
    trace["attempts"] = len(calls)
    report["run_sha256"] = pool["run_sha256"] = evaluation.run_fingerprint(runs, config)
    evaluation.write_json(source, report)
    evaluation.write_json(pool_path, pool)
    with pytest.raises(ValueError, match="回答调用|回答引用|核验预算"):
        evaluation.rescore_report(source, labels, tmp_path / "invalid.json")


@pytest.mark.parametrize("verification_retries", [1, 2])
def test_v5_retries_preserve_audit_requirement(
    source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, verification_retries: int,
) -> None:
    dialogue = _dialogue()
    original = dialogue.manager.research_json

    def retry(snapshot: LlmSnapshot, *, budget: ResearchBudget, **kwargs: Any) -> dict[str, Any]:
        if budget.phase in ("verification", "generation"):
            for _ in range(verification_retries if budget.phase == "verification" else 1):
                budget._begin(snapshot)
                budget._record(snapshot.provider, None)
        return original(snapshot, budget=budget, **kwargs)

    monkeypatch.setattr(dialogue.manager, "research_json", retry)
    report = evaluation.evaluate_corpus(tmp_path, source, include=["agentic"], dialogue=dialogue)
    trace = report["runs"]["agentic_en"]["queries"][0]["experiment"]
    assert trace["attempts"] == 5 and trace["retrieval_attempts"] == verification_retries + 1
    if verification_retries == 2:
        assert trace["stop_reason"] == "request_limit" and trace["error"]
        assert trace["answer"] is None and not trace["citations"]
        assert not report["runs_complete"] and report["comparison"] is None
        with pytest.raises(ValueError, match="完整"):
            evaluation.rescore_report(source, _labels(report), tmp_path / "blocked.json")
    else:
        assert trace["calls"][-1]["phase"] == "attribution" and trace["answer"]
        scored = evaluation.rescore_report(source, _labels(report), tmp_path / "retried.json")
        assert scored["runs_complete"]


def test_legacy_dialogue_report_rescores_without_routing_and_verification_policies(
    source: Path, tmp_path: Path,
) -> None:
    report = evaluation.evaluate_corpus(
        tmp_path, source, include=["hybrid", "adaptive", "agentic"], dialogue=_dialogue(),
    )
    labels = _labels(report)
    pool_path = Path(report["artifacts"]["pool"])
    pool = json.loads(pool_path.read_bytes())
    runs, config = report["runs"], report["experiment_config"]
    del config["v4_routing"]
    del config["v5_policy"]
    for language in ("zh", "en"):
        # Prior agentic runs planned before verification, including for simple lookups.
        for row in runs[f"agentic_{language}"]["queries"]:
            row["experiment"]["rounds"][0]["queries"].append("legacy subquery")
        group = runs[f"adaptive_{language}"]
        del group["route_reasons"]
        for row in group["queries"]:
            del row["experiment"]["route_reason"]
    report["run_sha256"] = pool["run_sha256"] = evaluation.run_fingerprint(runs, config)
    evaluation.write_json(source, report)
    evaluation.write_json(pool_path, pool)
    scored = evaluation.rescore_report(source, labels, tmp_path / "legacy.json")
    assert scored["runs"] == runs and len(scored["comparison"]) == 10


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
    assert trace["rounds"][0]["queries"] == [report["queries"][0]["query_zh"]]
    assert "reranker_id" not in trace and "translation" not in trace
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
        run = report["runs"][f"agentic_{row['language']}"]
        _assert_answer_costs(row, run)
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
    direct, failed = report["runs"]["adaptive_en"]["queries"][:2]
    assert direct["error"] is None and direct["experiment"]["attempts"] == 0
    assert direct["experiment"]["stop_reason"] == "direct"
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


@pytest.mark.parametrize("use_heldout", [False, True])
def test_serve_selects_fixed_report_and_reuses_reviewed_labels(
    source: Path, tmp_path: Path, sample_sites: list[Site], monkeypatch: pytest.MonkeyPatch,
    heldout: Path, use_heldout: bool,
) -> None:
    import api_test_app
    import uvicorn

    from archsearch import api

    queries = heldout if use_heldout else None
    labels = _labels(evaluation.evaluate_corpus(tmp_path, source, queries=queries))
    original = labels.read_bytes()
    monkeypatch.setattr(env_config, "load_env_config", lambda path: None)
    monkeypatch.setattr(env_config, "load_modern_map_env_config", lambda path: None)
    monkeypatch.setattr(sys, "argv", [
        "archsearch", "--home", str(tmp_path), "serve", "--judging-report", "rerank.json",
        *(["--judging-queries", str(heldout)] if use_heldout else []),
    ])

    def fixture_app(home: Path, *, judging_report: str, **kwargs: Any) -> Any:
        from functools import partial

        monkeypatch.setattr(
            api_test_app, "create_app",
            partial(api_test_app.create_app, judging_report=judging_report,
                    judging_queries=kwargs.get("judging_queries")),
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
        if use_heldout:
            evaluation.evaluate_corpus(tmp_path, custom)
            assert client.get("/api/judging").status_code == 409
        evaluation.evaluate_corpus(tmp_path, custom, queries=queries, include=["hybrid", "rerank"])
        state = client.get("/api/judging?report=evaluation.json").json()
        assert len(state["queries"]) == (40 if use_heldout else 20)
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
