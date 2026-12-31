"""The browser and the evaluator must agree on what a confirmed judgment means."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import pytest
from api_test_app import create_test_app
from fastapi.testclient import TestClient

from archsearch import evaluation
from archsearch.domain import ChronologyReview, Geography, HistoricalPhase, Site, SourceReference
from archsearch.search import SearchHit, SearchRequest

URL = "/api/judging"


@pytest.fixture
def client(
    tmp_path: Path, sample_sites: list[Site], monkeypatch: pytest.MonkeyPatch,
) -> TestClient:
    site = sample_sites[0]
    source = SourceReference(
        id="source", title="Original record", uri=site.source_uri,
        publisher="Fixture", excerpt=site.description,
    )
    sample_sites[0] = site.model_copy(update={
        "description_zh": "留有遗迹的古港。",
        "geography": Geography(countries=["IT"], regions=["europe-north-america"], source=source),
        "chronology": ChronologyReview(
            status="reviewed", method="fixture", reviewed_at="2026-01-01",
            default_phase_id="use", phases=[HistoricalPhase(
                id="use", kind="use", label="古港使用期", start_year=-50, end_year=100,
                precision="range", sources=[source],
            )],
        ),
        "source_refs": [
            source,
            SourceReference(id="empty", title="Empty", uri=site.source_uri, publisher="Fixture"),
        ],
    })

    class Index:
        def __init__(self, sites: list[Site], home: Path) -> None:
            pass

        def status(self) -> tuple[bool, None]:
            return True, None

    class Engine:
        def __init__(self, sites: list[Site], index: Index) -> None:
            pass

        def search(self, request: SearchRequest) -> tuple[list[SearchHit], int]:
            hits = [SearchHit(site=sample_sites[0], score=1, matched_fields=[])]
            if (tmp_path / "expand").exists() and request.query == first.query_en:
                hits.append(SearchHit(site=sample_sites[1], score=0.5, matched_fields=[]))
            return hits, len(hits)

    first = evaluation.load_queries()[0]
    monkeypatch.setattr(evaluation, "load_corpus", lambda: sample_sites)
    monkeypatch.setattr(evaluation, "SemanticIndex", Index)
    monkeypatch.setattr(evaluation, "SearchEngine", Engine)
    evaluation.evaluate_corpus(tmp_path, tmp_path / "reports/evaluation.json")
    return TestClient(create_test_app(tmp_path, sample_sites), base_url="http://localhost")


def _edit(state: dict[str, Any], **changes: Any) -> dict[str, Any]:
    return {
        "revision": state["revision"], "assessor": "Reviewer", "query_id": "q01",
        "site_id": "3", "relevance": 0, "evidence": "No direct evidence.", **changes,
    }


def test_blind_review_is_same_origin_and_has_no_rank_or_scores(
    client: TestClient, tmp_path: Path, sample_sites: list[Site],
) -> None:
    response = client.get(URL)
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    state = response.json()
    assert state["confirmed"] is False and state["assessor"] == ""
    assert state["comparison"] is None
    assert len(state["queries"]) == 20
    first = state["queries"][0]
    excerpt = {"title": "Original record", "excerpt": sample_sites[0].description,
               "uri": sample_sites[0].source_uri}
    assert first["candidates"] == [{
        "site_id": "3", "title": sample_sites[0].title,
        "description": sample_sites[0].description, "details": sample_sites[0].details,
        "description_zh": "留有遗迹的古港。",
        "types": ["port"], "names": ["Alias3"], "periods": ["roman"],
        "countries": ["IT"], "regions": ["europe-north-america"],
        "period_evidence": [sample_sites[0].period_evidence[0].model_dump()],
        "phases": [{
            "label": "古港使用期", "kind": "use", "precision": "range",
            "start_year": -50, "end_year": 100, "sources": [excerpt],
        }],
        "source_uri": sample_sites[0].source_uri, "relevance": None, "evidence": "",
        "excerpts": [excerpt],
    }]
    assert "semantic_zh" not in response.text and '"runs"' not in response.text
    headers = {"Origin": "https://outside.example"}
    assert client.get(URL, headers=headers).status_code == 403
    assert client.put(URL, json=_edit(state), headers=headers).status_code == 403
    assert client.post(URL + "/confirm", headers=headers, json={
        "revision": state["revision"], "assessor": "Reviewer",
    }).status_code == 403
    assert not (tmp_path / "reports/qrels.reviewed.json").exists()


def test_drafts_resume_and_incomplete_cannot_confirm(client: TestClient, tmp_path: Path) -> None:
    state = client.get(URL).json()
    partial = client.put(URL, json=_edit(state, relevance=None, assessor="", evidence="Draft"))
    assert partial.status_code == 200
    assert not partial.json()["confirmed"]
    state = client.get(URL).json()
    assert state["queries"][0]["candidates"][0]["evidence"] == "Draft"
    assert state["queries"][0]["candidates"][0]["relevance"] is None
    revision = state["revision"]
    for invalid in ({"evidence": " "}, {"relevance": True}, {"relevance": 3},
                    {"site_id": "1"}, {"query_id": "x"}, {"confirmed": True}):
        assert client.put(URL, json=_edit(state, **invalid)).status_code == 422
    assert client.post(URL + "/confirm", json={
        "revision": revision, "assessor": "Reviewer",
    }).status_code == 422
    assert client.get(URL).json() == state
    assert not json.loads((tmp_path / "reports/qrels.reviewed.json").read_bytes())["confirmed"]


def test_concurrent_tabs_do_not_overwrite(client: TestClient) -> None:
    state = client.get(URL).json()

    def save(grade: int) -> int:
        return client.put(URL, json=_edit(state, relevance=grade)).status_code

    with ThreadPoolExecutor(max_workers=2) as executor:
        codes = list(executor.map(save, [0, 2]))
    assert sorted(codes) == [200, 409]
    winner = codes.index(200) * 2
    assert client.get(URL).json()["queries"][0]["candidates"][0]["relevance"] == winner


def test_confirm_score_extend_and_reopen(client: TestClient, tmp_path: Path) -> None:
    path = tmp_path / "reports/qrels.reviewed.json"
    output = tmp_path / "reports/evaluation.json"
    state = client.get(URL).json()
    for group in state["queries"]:
        state = client.put(URL, json=_edit(
            state, query_id=group["query_id"], relevance=2, evidence="Fixture passage.",
        )).json()
    assert evaluation.evaluate_corpus(tmp_path, output, path)["metrics"] is None
    confirm = {"revision": state["revision"], "assessor": " "}
    assert client.post(URL + "/confirm", json=confirm).status_code == 422
    confirm["assessor"] = "Reviewer"
    original = output.read_bytes()
    confirmed = client.post(URL + "/confirm", json=confirm).json()
    assert confirmed["confirmed"] is True
    assert output.read_bytes() == original
    assert len(confirmed["comparison"]) == 4
    assert confirmed["comparison"] == client.get(URL).json()["comparison"]
    for result in confirmed["comparison"]:
        assert result["recall_at_5"] == result["ndcg_at_10"] == 1
        assert result["evaluated_queries"] == 20
        run_name = f"{result['method']}_{result['language']}"
        assert result["p95_elapsed_ms"] == json.loads(original)["runs"][run_name]["p95_elapsed_ms"]
    scored = evaluation.evaluate_corpus(tmp_path, output, path)
    assert scored["metrics"]["semantic_zh"]["recall_at_5"] == 1
    assert client.get(URL).json()["confirmed"] is True

    (tmp_path / "expand").touch()
    assert evaluation.evaluate_corpus(tmp_path, output, path)["metrics"] is None
    expanded = client.get(URL).json()
    added = expanded["queries"][0]["candidates"][0]
    assert added["site_id"] == "1" and added["description_zh"] == ""
    assert added["phases"] == added["countries"] == added["regions"] == []
    assert added["period_evidence"][0]["start"] is None
    assert expanded["confirmed"] is False
    assert expanded["comparison"] is None
    assert [item["relevance"] for item in expanded["queries"][0]["candidates"]] == [None, 2]
    assert client.put(URL, json=_edit(confirmed)).status_code == 409
    saved = client.put(URL, json=_edit(expanded, site_id="1")).json()
    again = client.post(URL + "/confirm", json={**confirm, "revision": saved["revision"]})
    assert again.json()["confirmed"] is True
    edited = client.put(URL, json=_edit(again.json())).json()
    assert edited["confirmed"] is False and edited["comparison"] is None
    assert evaluation.evaluate_corpus(tmp_path, output, path)["metrics"] is None


def test_review_keeps_scored_sources_and_drafts_after_pool_shrinks(
    client: TestClient, tmp_path: Path, sample_sites: list[Site],
) -> None:
    path = tmp_path / "reports/qrels.reviewed.json"
    output = tmp_path / "reports/evaluation.json"
    marker = tmp_path / "expand"
    marker.touch()
    report = evaluation.evaluate_corpus(tmp_path, output)
    payload = json.loads(Path(report["artifacts"]["qrels_template"]).read_bytes())
    for row in payload["judgments"]:
        row.update(relevance=2, evidence="Verified source.")
    payload.update(confirmed=True, assessor="Reviewer")
    payload["judgments"].append({
        "query_id": "q01", "site_id": "2", "relevance": None, "evidence": " ",
    })
    evaluation.write_json(path, payload)

    marker.unlink()
    scored = evaluation.evaluate_corpus(tmp_path, output, path)
    state = client.get(URL).json()
    assert state["confirmed"] is True
    assert state["comparison"] == scored["comparison"]
    assert state["comparison"][0]["recall_at_5"] == pytest.approx(19.5 / 20)
    candidates = state["queries"][0]["candidates"]
    assert [item["site_id"] for item in candidates] == ["1", "3"]
    assert candidates[0]["source_uri"] == sample_sites[1].source_uri
    assert candidates[0]["evidence"] == "Verified source."
    assert "runs" not in candidates[0]

    cleared = client.put(URL, json=_edit(state, site_id="1", relevance=None, evidence=""))
    assert cleared.status_code == 422
    assert client.get(URL).json()["revision"] == state["revision"]
    draft = client.put(URL, json=_edit(state, site_id="1", relevance=None, evidence="Check"))
    assert draft.status_code == 200
    saved = client.get(URL).json()
    assert saved["queries"][0]["candidates"][0]["evidence"] == "Check"
    assert saved["comparison"] is None
    confirm = {"revision": saved["revision"], "assessor": "Reviewer"}
    assert client.post(URL + "/confirm", json=confirm).status_code == 422
    changed = client.put(URL, json=_edit(saved, site_id="1", relevance=0)).json()
    confirm["revision"] = changed["revision"]
    result = client.post(URL + "/confirm", json=confirm).json()
    assert result["confirmed"] is True
    assert result["comparison"][0]["recall_at_5"] == 1
    assert client.get(URL).json()["queries"][0]["candidates"][0]["relevance"] == 0
    assert evaluation.evaluate_corpus(tmp_path, output, path)["metrics"]["bm25_zh"][
        "recall_at_5"
    ] == 1


@pytest.mark.parametrize("case", [
    "missing", "old_corpus", "changed_query", "wrong_source", "failed_run", "missing_hit",
    "missing_run", "corrupt_labels", "incomplete_ranking", "wrong_p95", "wrong_origin",
])
def test_wrong_or_incomplete_inputs_block_writes(
    client: TestClient, tmp_path: Path, case: str,
) -> None:
    state = client.get(URL).json()
    folder = tmp_path / "reports"
    report_path = folder / "evaluation.json"
    pool_path = folder / "evaluation.pool.json"
    reviewed = folder / "qrels.reviewed.json"
    report = json.loads(report_path.read_bytes())
    pool = json.loads(pool_path.read_bytes())
    if case == "missing":
        report_path.unlink()
    elif case == "old_corpus":
        report["corpus_sha256"] = pool["corpus_sha256"] = "old"
    elif case == "changed_query":
        pool["queries"][0]["query_zh"] = "变更"
    elif case == "wrong_source":
        pool["queries"][0]["candidates"][0]["source_uri"] = "https://other.invalid"
    elif case == "failed_run":
        report["runs"]["semantic_zh"]["queries"][0]["error"] = "failed"
    elif case == "missing_hit":
        pool["queries"][0]["candidates"] = []
        pool["pair_count"] -= 1
    elif case == "missing_run":
        del report["runs"]["bm25_en"]
    elif case == "incomplete_ranking":
        report["runs"]["semantic_en"]["queries"][0]["results"] = []
    elif case == "wrong_p95":
        report["runs"]["bm25_zh"]["p95_elapsed_ms"] = -1
    elif case == "wrong_origin":
        pool["queries"][0]["candidates"][0]["runs"] = []
    else:
        reviewed.write_text("{malformed", encoding="utf-8")
    if case != "missing":
        evaluation.write_json(report_path, report)
    evaluation.write_json(pool_path, pool)
    before = reviewed.read_bytes() if reviewed.exists() else None
    expected = 404 if case == "missing" else 409
    assert client.get(URL).status_code == expected
    assert client.put(URL, json=_edit(state)).status_code == expected
    assert (reviewed.read_bytes() if reviewed.exists() else None) == before
