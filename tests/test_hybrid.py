"""Hybrid ranking and offline Cross-Encoder contracts without external models."""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call

import numpy as np
import pytest

from archsearch.corpus import build_document
from archsearch.domain import Geography, Site, SourceReference
from archsearch.index import IndexUnavailable, SemanticIndex
from archsearch.reranking import Reranker
from archsearch.search import SearchEngine, SearchHit, SearchRequest
from archsearch.subdivisions import SubdivisionIndex


def test_hybrid_fuses_complete_rankings_without_zero_keyword_votes(
    sample_sites: list[Site],
) -> None:
    semantic = Mock(spec=SemanticIndex, sites=sample_sites)
    semantic.scores.return_value = np.array([0.8, 0.9, 0.1])
    engine = SearchEngine(sample_sites, semantic)
    engine.bm25.scores = Mock(return_value=np.array([10.0, 0.0, 9.0]))
    request = SearchRequest(query="harbor", limit=1)
    hits, total = engine.hybrid(request)
    assert total == 3
    assert [hit.site.id for hit in hits] == ["3"]
    assert hits[0].score == pytest.approx(1 / 61 + 1 / 62)
    assert "title" in hits[0].matched_fields
    semantic.scores.assert_called_once_with("harbor")
    semantic.scores_many.assert_not_called()
    engine.bm25.scores.assert_called_once_with("harbor")
    all_hits, _ = engine.hybrid(SearchRequest(query="harbor"))
    assert [hit.site.id for hit in all_hits] == ["3", "2", "1"]
    assert all_hits[-1].score == pytest.approx(1 / 61)


def test_hybrid_applies_source_filters_before_rrf_and_uses_id_for_ties(
    sample_sites: list[Site],
) -> None:
    source = SourceReference(id="geo", title="Geo", uri="https://example.org/", publisher="Test")
    membership = Geography(countries=["FR"], regions=["europe-north-america"], source=source)
    sites = [site.model_copy(update={"geography": membership}) for site in sample_sites]
    semantic = Mock(spec=SemanticIndex, sites=sites)
    semantic.scores.return_value = np.asarray([0.6, 0.9, 0.8])
    subdivisions = Mock(spec=SubdivisionIndex)
    subdivisions.ids.return_value = {"2", "3"}
    engine = SearchEngine(sites, semantic, subdivisions)
    engine.bm25.scores = Mock(return_value=np.array([9.0, 12.0, 2.0]))
    request = SearchRequest(
        query="harbor", type="port", country="FR", region="europe-north-america",
        subdivision="FR:75",
    )
    hits, total = engine.hybrid(request)
    subdivisions.ids.assert_called_once_with("FR", "FR:75")
    assert total == 2
    assert [hit.site.id for hit in hits] == ["2", "3"]
    assert [hit.score for hit in hits] == pytest.approx([1 / 61 + 1 / 62] * 2)


def test_hybrid_skips_empty_scope_and_propagates_missing_index(
    sample_sites: list[Site],
) -> None:
    semantic = Mock(spec=SemanticIndex, sites=sample_sites)
    semantic.scores.side_effect = IndexUnavailable("missing E5")
    engine = SearchEngine(sample_sites, semantic)
    reranker = Mock(spec=Reranker)
    assert engine.hybrid(SearchRequest(query="港口", type="absent"), reranker=reranker) == ([], 0)
    semantic.scores.assert_not_called()
    with pytest.raises(IndexUnavailable, match="missing E5"):
        engine.hybrid(SearchRequest(query="harbor"), reranker=reranker)
    reranker.scores.assert_not_called()


def test_expanded_hybrid_fuses_four_full_filtered_rankings_before_limit(
    sample_sites: list[Site],
) -> None:
    semantic = Mock(spec=SemanticIndex, sites=sample_sites)
    semantic.scores_many.return_value = (np.array([0.4, 1.0, 0.8]), np.array([0.6, 0.9, 0.7]))
    engine = SearchEngine(sample_sites, semantic)
    engine.bm25.scores = Mock(side_effect=[np.array([1, 10, 2]), np.array([3, 10, 0])])
    queries = ["港口", "harbor"]
    request = SearchRequest(query=queries[0], type="port", limit=1)
    hits, total = engine.search_expanded(request, queries, hybrid=True)
    # Site 2 wins three rankings, but has no keyword vote for the translation.
    # Site 3 wins overall only if second places count before applying limit=1.
    assert total == 2 and [hit.site.id for hit in hits] == ["3"]
    assert hits[0].score == pytest.approx(1 / 61 + 3 / 62)
    assert "title" in hits[0].matched_fields
    assert engine.bm25.scores.call_args_list == [call("港口"), call("harbor")]
    semantic.scores_many.assert_called_once_with(queries)
    semantic.scores.assert_not_called()


def test_expanded_hybrid_same_rank_multiset_breaks_ties_by_id(
    sample_sites: list[Site],
) -> None:
    semantic = Mock(spec=SemanticIndex, sites=sample_sites)
    semantic.scores_many.return_value = (np.array([1, 2, 3]), np.array([2, 1, 3]))
    engine = SearchEngine(sample_sites, semantic)
    engine.bm25.scores = Mock(side_effect=[np.array([1, 3, 2]), np.array([2, 3, 1])])
    hits, _ = engine.search_expanded(SearchRequest(query="港口"), ["港口", "port"], hybrid=True)
    # Sites 1 and 2 receive ranks (1, 1, 2, 3) and (2, 3, 1, 1) respectively.
    assert [hit.site.id for hit in hits] == ["1", "2", "3"]
    assert hits[0].score == hits[1].score


def test_expanded_hybrid_without_translation_matches_plain_hybrid(
    sample_sites: list[Site],
) -> None:
    semantic = Mock(spec=SemanticIndex, sites=sample_sites)
    semantic.scores.return_value = np.array([0.7, 1.0, 0.8])
    semantic.scores_many.return_value = (semantic.scores.return_value,)
    engine = SearchEngine(sample_sites, semantic)
    request = SearchRequest(query="Eastern harbor", type="port")
    hits, total = engine.search_expanded(request, [request.query], hybrid=True)
    assert (hits, total) == engine.hybrid(request)
    assert [hit.site.id for hit in hits] == ["2", "3"]
    assert [hit.score for hit in hits] == pytest.approx([1 / 61 + 1 / 62] * 2)


def test_expanded_hybrid_validates_before_scoring_and_never_falls_back(
    sample_sites: list[Site],
) -> None:
    semantic = Mock(spec=SemanticIndex, sites=sample_sites)
    semantic.scores_many.side_effect = IndexUnavailable("missing E5")
    engine = SearchEngine(sample_sites, semantic)
    engine.bm25.scores = Mock(return_value=np.array([1, 0, 1]))
    request = SearchRequest(query="harbor")
    with pytest.raises(ValueError, match="去重"):
        engine.search_expanded(request, ["harbor", " ＨＡＲＢＯＲ "], hybrid=True)
    queries = ["harbor", "港口"]
    empty = SearchRequest(query="harbor", type="missing")
    reranker = Mock(spec=Reranker)
    with pytest.raises(ValueError, match="混合检索"):
        engine.search_expanded(request, queries, reranker=reranker)
    assert engine.search_expanded(empty, queries, hybrid=True, reranker=reranker) == ([], 0)
    reranker.scores.assert_not_called()
    engine.bm25.scores.assert_not_called()
    semantic.scores_many.assert_not_called()
    with pytest.raises(IndexUnavailable, match="missing E5"):
        engine.search_expanded(request, queries, hybrid=True)


@pytest.mark.parametrize("expanded", [False, True])
def test_hybrid_reranks_same_top_fifty_before_applying_result_limit(
    sample_sites: list[Site], expanded: bool,
) -> None:
    sites = [
        sample_sites[0].model_copy(update={"id": str(i), "title": f"Harbor {i}"})
        for i in range(55)
    ]
    semantic = Mock(spec=SemanticIndex, sites=sites)
    semantic.scores.return_value = np.arange(len(sites), dtype=np.float32)
    semantic.scores_many.return_value = (
        semantic.scores.return_value, semantic.scores.return_value[::-1],
    )
    engine = SearchEngine(sites, semantic)
    query = "港口"

    def run(limit: int, model: Reranker | None = None) -> tuple[list[SearchHit], int]:
        request = SearchRequest(query=query, limit=limit)
        if expanded:
            return engine.search_expanded(request, [query, "harbor"], hybrid=True, reranker=model)
        return engine.hybrid(request, reranker=model)

    fused, total = run(50)
    assert total == 55 and len(fused) == 50
    reranker = Mock(spec=Reranker)
    reranker.scores.return_value = [0.0] * 49 + [2.5]
    hits, total = run(1, reranker)
    reranker.scores.assert_called_once_with(query, [build_document(hit.site) for hit in fused])
    assert total == 55 and len(hits) == 1
    assert hits[0].site == fused[-1].site
    assert hits[0].score == 2.5
    assert ("title" in hits[0].matched_fields) == expanded
    all_hits, _ = run(50, reranker)
    assert [hit.site.id for hit in all_hits] == [fused[-1].site.id] + [
        hit.site.id for hit in fused[:-1]
    ]


@pytest.fixture
def local_model(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Mock:
    directory = tmp_path / "reranker"
    directory.mkdir()
    (directory / "config.json").write_text("{}", encoding="utf-8")
    (directory / "model.safetensors").write_bytes(b"fixture")
    model = Mock()
    model.return_value.num_labels = 1
    model.return_value.predict.return_value = np.asarray([-0.4, 0.9])
    monkeypatch.setitem(sys.modules, "sentence_transformers", SimpleNamespace(CrossEncoder=model))
    return model


def test_reranker_loads_one_cpu_model_offline_and_identifies_its_content(
    tmp_path: Path, local_model: Mock,
) -> None:
    reranker = Reranker(tmp_path)
    assert reranker.model_id is None
    assert reranker.scores("港口", []) == []
    local_model.assert_not_called()
    for _ in range(2):
        assert reranker.scores("港口", ["harbor", "bath"]) == pytest.approx([-0.4, 0.9])
    local_model.assert_called_once()
    assert local_model.call_args.args == (str(tmp_path / "reranker"),)
    assert local_model.call_args.kwargs["local_files_only"] is True
    assert local_model.call_args.kwargs["trust_remote_code"] is False
    assert local_model.call_args.kwargs["device"] == "cpu"
    assert local_model.return_value.predict.call_args.args[0] == [
        ("港口", "harbor"), ("港口", "bath"),
    ]
    assert reranker.model_id and reranker.model_id.startswith("sha256:")
    (tmp_path / "reranker" / "model.safetensors").write_bytes(b"changed weights")
    changed = Reranker(tmp_path)
    changed.scores("港口", ["harbor", "bath"])
    assert changed.model_id != reranker.model_id


def test_missing_or_incompatible_model_stops_reranking(tmp_path: Path, local_model: Mock) -> None:
    reranker = Reranker(tmp_path)
    (tmp_path / "reranker" / "config.json").unlink()
    with pytest.raises(IndexUnavailable, match="reranker"):
        reranker.scores("harbor", ["port"])
    local_model.assert_not_called()
    (tmp_path / "reranker" / "config.json").write_text("{}", encoding="utf-8")
    local_model.return_value.num_labels = 2
    with pytest.raises(IndexUnavailable, match="单"):
        reranker.scores("harbor", ["port"])
    assert reranker.model_id is None


@pytest.mark.parametrize("result", [[0.5], [[0.1, 0.2], [0.3, 0.4]], [1.1, np.nan], [0, np.inf]])
def test_invalid_predictions_never_reach_rankings(
    tmp_path: Path, local_model: Mock, result: list[object],
) -> None:
    local_model.return_value.predict.return_value = result
    with pytest.raises(IndexUnavailable):
        Reranker(tmp_path).scores("harbor", ["foo", "bar"])
