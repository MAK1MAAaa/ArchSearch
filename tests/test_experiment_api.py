"""Exercise the same method selection, disclosures and evidence as the workbench."""

import json
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import httpx
import numpy as np
import pytest
from fastapi.testclient import TestClient

from archsearch.api import create_app
from archsearch.domain import Site
from archsearch.env_config import EnvLlmConfig
from archsearch.experiments import Dialogue, Experiments, TokenPrices
from archsearch.index import SemanticIndex
from archsearch.llm import LlmManager
from archsearch.search import SearchEngine, SearchRequest


def _semantic(sites: list[Site]) -> SemanticIndex:
    index = Mock(spec=SemanticIndex, sites=sites)
    index.scores.return_value = np.array([0.89, 0.8, 0.9])
    index.status.return_value = (True, None)
    return index


def _manager(calls: list[dict[str, Any]], *, remote: bool = False) -> LlmManager:
    def respond(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        calls.append(json.loads(body["messages"][1]["content"]))
        answers = [
            {"supports": ["E1"], "gaps": [], "follow_up": None},
            {"claims": [{"text": "An ancient port.", "sources": ["E1"]}]}, {"accepted": [1]},
        ]
        return httpx.Response(200, json={
            "choices": [{"message": {"content": json.dumps(answers[len(calls) - 1])}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 10},
        })

    endpoint = "https://model.invalid/v1" if remote else "http://127.0.0.1:8080/v1"
    return LlmManager.from_environment(
        EnvLlmConfig("openai", endpoint, "fixture-model", ()),
        transport=httpx.MockTransport(respond),
    )


@pytest.mark.parametrize("method", ["semantic", "bm25", "hybrid"])
def test_workbench_ranking_is_the_offline_ranking(
    tmp_path: Path, sample_sites: list[Site], method: str,
) -> None:
    semantic = _semantic(sample_sites)
    app = create_app(home=tmp_path, sites=sample_sites, semantic=semantic)
    conditions = {"query": "harbor", "type": "port", "limit": 1,
                  "mode": "bm25" if method == "bm25" else "semantic"}
    with TestClient(app, base_url="http://localhost") as client:
        result = client.post("/api/experiments", json={"method": method, "search": conditions})
        assert result.status_code == 200
        data = result.json()
        offline = Experiments(app.state.engine, tmp_path).run(
            SearchRequest.model_validate(conditions), method,
        )
        assert data["total_candidates"] == offline.total == 2
        assert data["results"] == [hit.model_dump(mode="json") for hit in offline.hits]
        trace = data["experiment"]
        assert trace["method"] == method and trace["attempts"] == 0
        assert trace["retrieval_cost_usd"] == 0
        assert trace["retrieval_ms"] == data["elapsed_ms"]


def test_adaptive_single_intent_sends_nothing_and_returns_hybrid_results(
    tmp_path: Path, sample_sites: list[Site],
) -> None:
    calls: list[dict[str, Any]] = []
    app = create_app(home=tmp_path, sites=sample_sites, semantic=_semantic(sample_sites),
                     llm=_manager(calls, remote=True))
    with TestClient(app, base_url="http://localhost") as client:
        search = {"query": "ancient harbors", "type": "port"}
        url = "/api/experiments"
        baseline = client.post(url, json={"search": search, "method": "hybrid"})
        response = client.post(url, json={
            "search": search, "method": "adaptive", "llm_revision": 1, "allow_remote": True,
            "remote_target": {
                "provider": "openai", "base_url": "https://model.invalid/v1",
                "model": "fixture-model",
            },
        })
    assert response.status_code == baseline.status_code == 200
    assert response.json()["results"] == baseline.json()["results"]
    trace = response.json()["experiment"]
    assert trace["route_reason"] == "single_intent" and trace["stop_reason"] == "direct"
    assert trace["attempts"] == 0 and trace["calls"] == calls == []
    assert trace["api_cost_usd"] == trace["retrieval_cost_usd"] == 0


def test_experiments_do_not_silently_substitute_another_method(
    tmp_path: Path, sample_sites: list[Site],
) -> None:
    app = create_app(home=tmp_path, sites=sample_sites, semantic=_semantic(sample_sites))
    with TestClient(app, base_url="http://localhost") as client:
        search = {"query": "harbor"}
        for body in [
            {"method": "hybrid", "allow_remote": True},
            {"method": "other"}, {"method": "bm25"}, {"method": "agentic"},
            {"method": "adaptive", "allow_remote": "yes", "llm_revision": 1},
            {"method": "decompose", "llm_revision": True},
            {"method": "hybrid", "search": {**search, "enhance": True, "llm_revision": 1}},
            {"method": "hybrid", "api_key": "do-not-echo"},
        ]:
            result = client.post("/api/experiments", json={"search": search, **body})
            assert result.status_code == 422 and "do-not-echo" not in result.text
        missing = client.post("/api/experiments", json={"method": "rerank", "search": search})
        assert missing.status_code == 503 and "reranker" in missing.text


@pytest.mark.parametrize("remote", [True, False])
def test_api_uses_only_authorized_model_and_returns_frozen_evidence(
    tmp_path: Path, sample_sites: list[Site], remote: bool,
) -> None:
    calls: list[dict[str, Any]] = []
    app = create_app(home=tmp_path, sites=sample_sites, semantic=_semantic(sample_sites),
                     llm=_manager(calls, remote=remote))
    with TestClient(app, base_url="http://localhost") as client:
        url = "/api/experiments"
        payload = {"search": {"query": "harbor", "type": "port"},
                   "method": "agentic", "llm_revision": 1}
        origin = {"Origin": "https://other.invalid"}
        assert client.post(url, json=payload, headers=origin).status_code == 403
        assert client.post(url, json={**payload, "llm_revision": 0}).status_code == 409
        target = {"provider": "openai", "base_url": "https://model.invalid/v1",
                  "model": "fixture-model"}
        if remote:
            assert client.post(url, json=payload).status_code == 503
            assert client.post(url, json={**payload, "allow_remote": True}).status_code == 422
            for changed in ({"provider": "ollama"}, {"model": "other"},
                            {"base_url": "https://other.invalid/v1"}):
                stale = {**payload, "allow_remote": True, "remote_target": {**target, **changed}}
                assert client.post(url, json=stale).status_code == 409
        assert not calls
        response = client.post(url, json={**payload, "allow_remote": remote,
                                          "remote_target": target if remote else None})
        assert response.status_code == 200
        trace = response.json()["experiment"]
        assert trace["attempts"] == len(calls) == 3
        assert trace["retrieval_attempts"] == 1 and trace["input_tokens"] == 300
        assert trace["api_cost_usd"] == (None if remote else 0)
        assert trace["answer"] == "An ancient port.〔E1〕"
        source = trace["citations"][0]
        assert source["uri"] == response.json()["results"][0]["site"]["source_uri"]
        assert calls[0]["searches"] == ["harbor"] and calls[0]["evidence"]
        assert calls[2]["claims"][0]["evidence"] == [calls[0]["evidence"][0]]
        assert "base_url" not in response.text and "model.invalid" not in response.text


def test_prices_split_retrieval_and_answer(tmp_path: Path, sample_sites: list[Site]) -> None:
    for price in (-1.0, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            TokenPrices(price, 1)
    costs = TokenPrices(10, 20)
    assert costs.charge(None, 11) is None
    manager = _manager([], remote=True)
    dialogue = Dialogue(manager, manager.snapshot(1), allow_remote=True, prices=costs)
    runner = Experiments(SearchEngine(sample_sites, _semantic(sample_sites)), tmp_path)
    trace = runner.run(SearchRequest(query="harbor"), "agentic", dialogue=dialogue).trace
    assert trace["api_cost_usd"] == pytest.approx(0.0036)
    assert trace["retrieval_cost_usd"] == pytest.approx(0.0012)
    assert [call["phase"] for call in trace["calls"]] == [
        "verification", "generation", "attribution",
    ]
    assert sum(call["api_cost_usd"] for call in trace["calls"]) == pytest.approx(0.0036)


def test_native_local_model_receives_a_json_schema_for_each_phase(
    tmp_path: Path, sample_sites: list[Site],
) -> None:
    answers: list[dict[str, Any]] = [
        {"supports": ["E1"], "gaps": [], "follow_up": None},
        {"claims": [{"text": "An ancient port.", "sources": ["E1"]}]}, {"accepted": [1]},
    ]

    def respond(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        answer = answers.pop(0)
        schema = body["format"]
        assert schema["type"] == "object" and schema["additionalProperties"] is False
        assert set(schema["required"]) == set(answer)
        return httpx.Response(200, json={"message": {"content": json.dumps(answer)}})

    manager = LlmManager.from_environment(
        EnvLlmConfig("ollama", "http://127.0.0.1:11434", "fixture", ()),
        transport=httpx.MockTransport(respond),
    )
    experiment = Experiments(SearchEngine(sample_sites, _semantic(sample_sites)), tmp_path)
    trial = experiment.run(
        SearchRequest(query="harbor"), "agentic", dialogue=Dialogue(manager, manager.snapshot(1)),
    )
    assert not answers and trial.trace["answer"] == "An ancient port.〔E1〕"
