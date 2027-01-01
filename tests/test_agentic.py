"""Bounded research tests with no model weights or external services."""

from typing import Any
from unittest.mock import Mock

import pytest

from archsearch.agentic import AgenticResult, Method, run_agentic
from archsearch.constraints import Constraints
from archsearch.corpus import build_document
from archsearch.domain import Site, SourceReference
from archsearch.index import IndexUnavailable
from archsearch.llm import (
    ConfigConflict,
    LlmManager,
    LlmSnapshot,
    LlmUnavailable,
    ResearchBudget,
)
from archsearch.reranking import Reranker
from archsearch.search import SearchEngine, SearchHit, SearchRequest

SNAPSHOT = LlmSnapshot("ollama", "http://127.0.0.1:11434", "fixture", 1)
DIRECT: dict[str, list[str]] = {"queries": []}
APPROVED = {"accepted": [1]}
SUFFICIENT = {"supports": ["E1"], "gaps": [], "follow_up": None}
ANSWER = {"claims": [{"text": "An ancient port.", "sources": ["E1"]}]}


class Catalogue(SearchEngine):
    def __init__(self, rankings: list[list[Site]]) -> None:
        self.rankings = iter(rankings)
        self.requests: list[SearchRequest] = []

    def hybrid(
        self, request: SearchRequest, *, reranker: Reranker | None = None,
    ) -> tuple[list[SearchHit], int]:
        self.requests.append(request)
        return [SearchHit(site=s, score=1, matched_fields=[]) for s in next(self.rankings)], 3


class Script(LlmManager):
    def __init__(self, *replies: dict[str, Any] | Exception) -> None:
        self.replies = iter(replies)
        self.payloads: list[dict[str, Any]] = []
        self.reserved: list[bool] = []

    def research_json(
        self, snapshot: LlmSnapshot, *, instruction: str, payload: dict[str, Any],
        budget: ResearchBudget, allow_remote: bool = False, schema: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        assert not allow_remote
        assert schema is not None and schema["additionalProperties"] is False
        self.payloads.append(payload)
        self.reserved.append(budget.reserve_answer)
        budget._begin(snapshot)
        reply = next(self.replies)
        if isinstance(reply, Exception):
            budget._record(snapshot.provider, None)
            raise reply
        budget._record(snapshot.provider, {"prompt_eval_count": 10, "eval_count": 2})
        return reply


def research(
    engine: Catalogue, script: Script, method: Method = "agentic",
    budget: ResearchBudget | None = None, *, query: str = "port",
) -> AgenticResult:
    return run_agentic(
        engine, SearchRequest(query=query, country="IT", type="port", limit=2),
        method=method, llm=script, snapshot=SNAPSHOT, budget=budget or ResearchBudget(),
    )


def test_index_failure_after_verification_preserves_spend_and_first_ranking(
    sample_sites: list[Site],
) -> None:
    class Unavailable(Catalogue):
        def hybrid(
            self, request: SearchRequest, *, reranker: Reranker | None = None,
        ) -> tuple[list[SearchHit], int]:
            if self.requests:
                raise IndexUnavailable("索引已变更")
            return super().hybrid(request, reranker=reranker)

    result = research(Unavailable([sample_sites]), Script(
        {"supports": [], "gaps": ["other port"], "follow_up": "harbor"},
    ))
    assert result.stop_reason == "index_error" and result.error == "索引已变更"
    assert len(result.results) == 2 and result.answer is None
    assert result.retrieval_attempts == 1 and result.retrieval_input_tokens == 10


def test_adaptive_direct_vs_required_decomposition(sample_sites: list[Site]) -> None:
    direct = research(Catalogue([sample_sites]), Script(), "adaptive")
    assert direct.stop_reason == "direct" and direct.retrieval_attempts == 0
    assert direct.route_reason == "single_intent" and direct.planning_ms == 0
    assert direct.rounds[0].queries == ["port"] and direct.answer is None
    refused = research(Catalogue([sample_sites]), Script(DIRECT), "decompose")
    assert refused.route_reason == "forced" and refused.retrieval_attempts == 1
    assert refused.error and refused.stop_reason == "invalid_response"
    assert refused.results == direct.results


@pytest.mark.parametrize("method", ["decompose", "adaptive"])
def test_v4_rrf_filters_and_normalization(sample_sites: list[Site], method: Method) -> None:
    east, bath, west = sample_sites
    engine = Catalogue([[east, west], [west, bath]])
    script = Script({"queries": [" ＰＯＲＴ and forts ", "western"]})
    result = research(engine, script, method, query="port and forts")
    assert [req.query for req in engine.requests] == ["port and forts", "western"]
    assert result.route_reason == ("forced" if method == "decompose" else "multiple_parts")
    assert all(req.type == "port" and req.country == "IT" for req in engine.requests)
    assert result.stop_reason == "decomposed" and result.total_candidates == 3
    assert len(result.results) == 2 and result.results[0].site == west
    assert result.results[0].score == pytest.approx(1 / 61 + 1 / 62)


def test_forced_single_target_takes_first_distinct_phrase(sample_sites: list[Site]) -> None:
    script = Script({"queries": [" ＰＯＲＴ ", "port facilities"]})
    result = research(Catalogue([sample_sites, sample_sites]), script, "decompose")
    assert result.stop_reason == "decomposed"
    assert result.rounds[0].queries == ["port", "port facilities"]


def test_adaptive_redundant_plan_keeps_direct_ranking_and_records_actual_call(
    sample_sites: list[Site],
) -> None:
    script = Script({"queries": ["Harbors OR docks"]})
    result = research(Catalogue([sample_sites]), script, "adaptive", query="harbors or docks")
    assert result.stop_reason == "direct" and result.route_reason == "multiple_parts"
    assert result.retrieval_attempts == 1 and len(script.payloads) == 1
    assert result.rounds[0].queries == ["harbors or docks"]


def test_v4_expands_original_once_then_reranks_the_fused_candidates_once(
    sample_sites: list[Site],
) -> None:
    east, bath, west = sample_sites
    engine = Mock(spec=SearchEngine)
    hits = [SearchHit(site=site, score=1, matched_fields=[]) for site in sample_sites]
    engine.search_expanded.return_value = ([hits[0], hits[2]], 3)
    engine.hybrid.return_value = ([hits[2], hits[1]], 3)
    reranker = Mock(spec=Reranker)
    reranker.scores.return_value = [0.4, 0.7, 0.7]
    query = "码头与浴场"
    request = SearchRequest(query=query, country="IT", limit=2)
    result = run_agentic(
        engine, request, method="adaptive", llm=Script({"queries": ["Docks and baths", "浴场"]}),
        snapshot=SNAPSHOT, budget=ResearchBudget(), reranker=reranker,
        translation="docks and baths",
    )
    full = request.model_copy(update={"limit": 50})
    engine.search_expanded.assert_called_once_with(
        full, [query, "docks and baths"], hybrid=True, reranker=None,
    )
    engine.hybrid.assert_called_once_with(full.model_copy(update={"query": "浴场"}), reranker=None)
    reranker.scores.assert_called_once_with(query, [build_document(s) for s in (west, east, bath)])
    assert result.rounds[0].queries == [query, "浴场"]
    assert [h.site for h in result.results] == [east, bath]
    assert result.total_candidates == 3


def test_three_rounds_bind_verified_sources_and_split_cost(sample_sites: list[Site]) -> None:
    east, bath, west = sample_sites
    script = Script(
        {"supports": ["E1"], "gaps": ["western"], "follow_up": "west"},
        {"supports": ["E1"], "gaps": ["eastern"], "follow_up": "east"},
        {"supports": ["E1", "E3"], "gaps": ["date"], "follow_up": "dates"},
        {"claims": [{"text": "Two ancient ports.", "sources": ["E1", "E3"]}]}, APPROVED,
    )
    budget = ResearchBudget()
    result = research(Catalogue([[east], [east, bath], [west]]), script, budget=budget)
    assert result.stop_reason == "round_limit" and result.gaps == ["date"]
    assert result.answer == "Two ancient ports.〔E1〕〔E3〕"
    assert [c.site_id for c in result.citations] == [east.id, west.id]
    assert all(c.claim == "Two ancient ports." for c in result.citations)
    assert [r.new_site_ids for r in result.rounds] == [[east.id], [bath.id], [west.id]]
    assert [r.queries for r in result.rounds] == [["port"], ["port west"], ["port east"]]
    assert result.retrieval_attempts == 3 and budget.attempts == 5
    assert result.retrieval_input_tokens == 30 and result.retrieval_output_tokens == 6
    assert budget.input_tokens == 50 and budget.output_tokens == 10
    assert script.reserved == [True, True, True, False, False]
    assert script.payloads[0]["searches"] == ["port"]
    assert [r.decision for r in result.rounds] == ["follow_up", "follow_up", "round_limit"]
    assert result.rounds[-1].verified_ids == ["E1", "E3"]
    snippets = script.payloads[-2]["evidence"]
    assert [s["id"] for s in snippets] == ["E1", "E3"]
    assert all(set(s) == {"id", "title", "excerpt"} for s in snippets)


def test_only_local_excerpt_and_url_are_used(sample_sites: list[Site]) -> None:
    site = sample_sites[0]
    ref = SourceReference(
        id="ref", title="Entry", publisher="Fixture", uri=site.source_uri,
        excerpt="Ancient port. " + "a" * 500,
    )
    site = site.model_copy(update={
        "source_refs": [
            ref.model_copy(update={"id": "translation:1", "excerpt": "Invented port."}), ref,
        ],
    })
    result = research(Catalogue([[site]]), Script(SUFFICIENT, ANSWER, APPROVED))
    assert result.stop_reason == "sufficient" and not result.error
    citation, = result.citations
    assert citation.source_id == ref.id and citation.uri == ref.uri
    assert citation.excerpt == ref.excerpt[:320]


@pytest.mark.parametrize("bad_reply", [
    {"claims": [{"text": "Wrong ID.", "sources": ["E2"]}]},
    {"claims": [{"text": "http://made.up/", "sources": ["E1"]}]},
    {"claims": [{"text": "Fake〔E2〕", "sources": ["E1"]}]},
    {"claims": [{"text": "Claim", "sources": ["E1"], "uri": "https://made.up"}]},
    {"claims": [{"text": "Claim", "sources": []}]},
])
def test_untrusted_claims_rejected_atomically(
    sample_sites: list[Site], bad_reply: dict[str, Any],
) -> None:
    result = research(Catalogue([sample_sites]), Script(SUFFICIENT, bad_reply))
    assert result.error and result.stop_reason == "invalid_response"
    assert result.answer is None and not result.citations
    assert result.results and result.evidence


def test_no_new_evidence_stops_and_keeps_verified_partial_answer(
    sample_sites: list[Site],
) -> None:
    verdict = {"supports": ["E1"], "gaps": ["age"], "follow_up": "dating"}
    result = research(Catalogue([sample_sites] * 2), Script(verdict, ANSWER, APPROVED))
    assert result.stop_reason == "no_new_evidence" and result.gaps == ["age"]
    assert result.answer and len(result.evidence) == 3


def test_refusal_and_repeated_followup(sample_sites: list[Site]) -> None:
    verdict = {"supports": [], "gaps": ["age"], "follow_up": "PORT"}
    result = research(Catalogue([sample_sites]), Script(verdict))
    assert result.stop_reason == "no_followup" and result.gaps == ["age"]
    assert not result.answer and not result.citations
    empty = research(Catalogue([[]]), Script())
    assert empty.stop_reason == "no_evidence" and not empty.answer


def test_model_errors_preserve_rankings_and_propagate_revision_conflict(
    sample_sites: list[Site],
) -> None:
    result = research(Catalogue([sample_sites]), Script(LlmUnavailable("offline")))
    assert result.results and result.stop_reason == "model_error" and result.error == "offline"
    assert result.retrieval_input_tokens is None
    with pytest.raises(ConfigConflict):
        research(Catalogue([sample_sites]), Script(ConfigConflict()))


def test_budget_checks_before_search_and_after_response(sample_sites: list[Site]) -> None:
    budget = ResearchBudget(cancelled=lambda: True)
    result = research(Catalogue([]), Script(), budget=budget)
    assert result.stop_reason == "cancelled" and result.error
    budget = ResearchBudget()
    budget.deadline = 0
    assert research(Catalogue([]), Script(), budget=budget).stop_reason == "timeout"
    script = Script(SUFFICIENT)
    budget = ResearchBudget(cancelled=lambda: bool(script.payloads))
    result = research(Catalogue([sample_sites]), script, budget=budget)
    assert result.results and result.stop_reason == "cancelled" and not result.answer
    assert not budget.reserve_answer


def test_retry_usage_reserves_calls_for_generation_and_attribution(
    sample_sites: list[Site],
) -> None:
    budget = ResearchBudget()
    # Two earlier transport attempts in the same research session consumed the allowance.
    budget._begin(SNAPSHOT)
    budget._begin(SNAPSHOT)
    verdict = {"supports": ["E1"], "gaps": ["date"], "follow_up": "more"}
    result = research(Catalogue([sample_sites]), Script(verdict, ANSWER, APPROVED), budget=budget)
    assert result.stop_reason == "budget_exhausted" and result.gaps == ["date"]
    assert result.answer and len(result.rounds) == 1
    assert budget.attempts == 5 and result.retrieval_attempts == 3


def test_invalid_verification_cannot_trigger_generation(sample_sites: list[Site]) -> None:
    verdict = {"supports": ["E9"], "gaps": [], "follow_up": None}
    result = research(Catalogue([sample_sites]), Script(verdict))
    assert result.stop_reason == "invalid_response" and result.error
    assert result.evidence and not result.answer and not result.citations


def test_mixed_length_rankings_and_generation_failure(sample_sites: list[Site]) -> None:
    script = Script(
        {"supports": ["E1"], "gaps": ["east"], "follow_up": "east"},
        SUFFICIENT, LlmUnavailable("offline"),
    )
    result = research(Catalogue([sample_sites[:1], sample_sites[1:]]), script)
    assert result.error == "offline" and result.stop_reason == "model_error"
    assert result.retrieval_attempts == 2 and result.retrieval_input_tokens == 20
    assert len(result.evidence) == 3 and not result.citations and not result.answer


def test_followup_can_cite_another_passage_of_the_same_site(sample_sites: list[Site]) -> None:
    site = sample_sites[0]
    script = Script(
        {"supports": ["E1"], "gaps": ["excavation"], "follow_up": "excavated"},
        {"supports": ["E1", "E2"], "gaps": [], "follow_up": None},
        {"claims": [{"text": site.details, "sources": ["E2"]}]}, APPROVED,
    )
    result = research(Catalogue([[site]] * 3), script)
    assert result.stop_reason == "sufficient"
    assert [r.new_site_ids for r in result.rounds] == [[site.id], [site.id]]
    assert [e.excerpt for e in result.evidence] == [site.description, site.details]
    citation, = result.citations
    assert citation.source_id == f"{site.id}:details" and citation.excerpt == site.details
    assert len(result.results) == 1


def test_same_excerpt_in_different_fields_does_not_extend_research(
    sample_sites: list[Site],
) -> None:
    site = sample_sites[0].model_copy(update={"details": sample_sites[0].description})
    verdict = {"supports": ["E1"], "gaps": ["age"], "follow_up": "surviving"}
    result = research(Catalogue([[site]] * 2), Script(verdict, ANSWER, APPROVED))
    assert result.stop_reason == "no_new_evidence"
    assert len(result.evidence) == 1 and not result.rounds[-1].new_site_ids


def test_long_passage_keeps_the_original_text_around_each_match(sample_sites: list[Site]) -> None:
    description = "Ancient port. " + "Unrelated sentence. " * 35 + "考古发掘始于晚清。"
    site = sample_sites[0].model_copy(update={"description": description})
    script = Script(
        {"supports": ["E1"], "gaps": ["发掘年代"], "follow_up": "考古发掘"},
        {"supports": ["E2"], "gaps": [], "follow_up": None},
        {"claims": [{"text": "考古发掘始于晚清。", "sources": ["E2"]}]}, APPROVED,
    )
    result = research(Catalogue([[site]] * 2), script)
    assert result.stop_reason == "sufficient"
    first, last = result.evidence
    assert first.excerpt.startswith("Ancient port.") and "考古发掘" in last.excerpt
    assert first.source_id == last.source_id == f"{site.id}:description"
    citation, = result.citations
    assert citation.excerpt == last.excerpt and citation.excerpt in description
    assert len(citation.excerpt) <= 320


def test_quoted_name_limits_evidence_without_changing_the_original_request(
    sample_sites: list[Site],
) -> None:
    # A more highly ranked place with a similar name must not enter the evidence prompt.
    places = [
        sample_sites[0].model_copy(update={"title": "Romeo"}),
        sample_sites[1].model_copy(update={"title": "Rome"}),
    ]
    engine = Catalogue([places, places])
    model = Script(SUFFICIENT, ANSWER, APPROVED)
    result = run_agentic(
        engine, SearchRequest(query="查找“Rome”的古迹"), method="agentic", llm=model,
        snapshot=SNAPSHOT, budget=ResearchBudget(),
    )
    assert [request.query for request in engine.requests] == ["查找“Rome”的古迹"]
    assert [item.title for item in result.evidence] == ["Rome"]
    assert [item["title"] for item in model.payloads[0]["evidence"]] == ["Rome"]
    assert result.citations[0].site_id == places[1].id


@pytest.mark.parametrize("name", ['"Unknown"', "「无此原名」"])
def test_no_reference_to_quoted_name_prevents_generation(
    name: str, sample_sites: list[Site],
) -> None:
    model = Script()
    result = run_agentic(
        Catalogue([sample_sites, sample_sites]), SearchRequest(query=f"Find {name}"),
        method="agentic", llm=model, snapshot=SNAPSHOT, budget=ResearchBudget(),
    )
    assert result.stop_reason == "no_evidence" and result.answer is None and result.results
    assert result.evidence == [] and not model.payloads


def test_joint_search_keeps_initial_candidates_and_rescores_only_new_sites(
    sample_sites: list[Site],
) -> None:
    east, _, west = sample_sites
    hits = [SearchHit(site=site, score=score, matched_fields=[])
            for site, score in zip(sample_sites, [0.9, 0.1, 0.8], strict=True)]
    engine = Mock(spec=SearchEngine)
    engine.search_expanded.return_value = (hits[:2], 3)
    engine.hybrid.return_value = ([hits[1], hits[2]], 3)
    model = Mock(spec=Reranker)
    model.scores.return_value = [0.8]
    query = "甲城的码头和浴场"
    request = SearchRequest(query=query, country="IT", type="port", limit=2)
    result = run_agentic(
        engine, request, method="joint_v3", llm=Script({"queries": ["浴场", "浴场"]}),
        snapshot=SNAPSHOT, budget=ResearchBudget(), reranker=model, translation="port and bath",
    )
    first = request.model_copy(update={"limit": 50})
    engine.search_expanded.assert_called_once_with(
        first, [query, "port and bath"], hybrid=True, reranker=model,
    )
    engine.hybrid.assert_called_once_with(
        first.model_copy(update={"query": query + " 浴场"}), reranker=None,
    )
    model.scores.assert_called_once_with(query, [build_document(west)])
    assert [hit.site for hit in result.results] == [east, west]
    assert result.total_candidates == 3 and result.rounds[0].queries == [query, query + " 浴场"]


def test_missing_conjunction_requires_one_source_before_generation(
    sample_sites: list[Site],
) -> None:
    east, bath, west = sample_sites
    complete = west.model_copy(update={"description": "An ancient port with a Roman bath."})
    query = "Find port and bath"
    single = research(Catalogue([[east, bath]]), Script(), "agentic_single", query=query)
    assert single.stop_reason == "single_round" and single.gaps
    assert single.answer is None and not single.citations and not single.retrieval_attempts
    engine = Catalogue([[east, bath], [complete]])
    script = Script(
        {"supports": ["E3"], "gaps": [], "follow_up": "unused"},
        {"claims": [{"text": "There is a bath at the port.", "sources": ["E3"]}]}, APPROVED,
    )
    full = research(engine, script, query=query)
    assert full.stop_reason == "sufficient" and len(full.rounds) == 2
    assert all(r.country == "IT" and r.type == "port" for r in engine.requests)
    assert engine.requests[1].query == query + " bath"
    assert [e["id"] for e in script.payloads[0]["evidence"]] == ["E3"]
    assert full.rounds[0].gaps and full.rounds[1].verified_ids == ["E3"]
    assert full.citations[0].site_id == complete.id


def test_local_constraint_never_turns_a_location_fragment_into_support(
    sample_sites: list[Site],
) -> None:
    site = sample_sites[0].model_copy(update={
        "description": "A settlement in North Macedonia.", "title": "Fortress",
    })
    result = research(Catalogue([[site]]), Script(), "agentic_single",
                      query="Find settlements in North Africa")
    assert not result.citations and not result.answer and result.gaps


def test_frozen_translation_checks_evidence_without_replacing_the_question(
    sample_sites: list[Site],
) -> None:
    hit = SearchHit(site=sample_sites[0], score=1, matched_fields=[])
    engine = Mock(spec=SearchEngine)
    engine.search_expanded.return_value = ([hit], 1)
    engine.hybrid.return_value = ([hit], 1)
    query = "寻找港口和浴场"
    result = run_agentic(
        engine, SearchRequest(query=query), method="agentic", llm=Script(),
        snapshot=SNAPSHOT, budget=ResearchBudget(), translation="port and bath",
    )
    assert result.stop_reason == "no_new_evidence" and result.answer is None
    assert result.rounds[1].queries == [query + " bath"]
    assert not result.rounds[1].verified_ids


def test_no_followup_if_sufficient_and_audit_uses_only_cited_evidence(
    sample_sites: list[Site],
) -> None:
    script = Script(
        {"supports": ["E1", "E2"], "gaps": [], "follow_up": "more"},
        {"claims": [ANSWER["claims"][0], {"text": "Invented.", "sources": ["E2"]}]},
        APPROVED,
    )
    result = research(Catalogue([sample_sites]), script)
    assert len(result.rounds) == 1 and result.rounds[0].decision == "sufficient"
    assert result.answer == "An ancient port.〔E1〕" and result.rejected_claims == 1
    assert [ref.id for ref in result.citations] == ["E1"]
    assert [[s["id"] for s in check["evidence"]] for check in script.payloads[-1]["claims"]] == [
        ["E1"], ["E2"],
    ]
    assert result.gaps and not result.rounds[0].gaps


@pytest.mark.parametrize(("accepted", "stop"), [([], "no_evidence"), ([2], "invalid_response")])
def test_no_unaudited_claims_in_answer(
    sample_sites: list[Site], accepted: list[int], stop: str,
) -> None:
    result = research(Catalogue([sample_sites]), Script(SUFFICIENT, ANSWER, {"accepted": accepted}))
    assert result.stop_reason == stop
    assert not result.answer and not result.citations


def test_long_query_does_not_lose_constraints_in_followup(sample_sites: list[Site]) -> None:
    script = Script(
        {"supports": [], "gaps": ["missing"], "follow_up": "new"},
    )
    result = research(Catalogue([sample_sites]), script, query="a" * 499)
    assert result.stop_reason == "no_followup" and len(result.rounds) == 1


@pytest.mark.parametrize(("query", "partial", "complete"), [
    ("查找在罗马的浴场和城墙", "罗马的城墙", "罗马城墙附近有浴场"),
    ("查找在罗马的浴场和城墙", "迦太基的浴场和城墙", "罗马城墙附近有浴场"),
    ("查找塔和桥", "只有一座塔", "塔旁有古桥"),
    ("查找港口和浴场的遗址", "发现古代浴场", "这个遗址包含港口和浴场"),
    ("Find the ancient towers and walls at Rome", "Rome Ancient Walls",
     "The ancient walls and towers of Rome"),
])
def test_shared_modifier_does_not_replace_a_missing_entity(
    query: str, partial: str, complete: str,
) -> None:
    checks = Constraints.parse(query)
    assert checks.missing(partial) and checks.missing(complete) is None


def test_oversized_missing_terms_end_search_without_truncation(sample_sites: list[Site]) -> None:
    query = "".join(chr(0x5000 + i) for i in range(180))
    site = sample_sites[0].model_copy(update={"title": "西港"})
    result = research(Catalogue([[site]]), Script(), query=query)
    assert result.stop_reason == "no_followup" and result.gaps and result.answer is None


def test_generation_retry_cannot_bypass_attribution(sample_sites: list[Site]) -> None:
    budget = ResearchBudget()
    for _ in range(3):
        budget._begin(SNAPSHOT)
    result = research(Catalogue([sample_sites]), Script(SUFFICIENT, ANSWER), budget=budget)
    assert result.stop_reason == "request_limit" and result.error
    assert result.answer is None and not result.citations and budget.attempts == 5


def test_compound_cannot_be_assembled_from_unrelated_mentions() -> None:
    checks = Constraints.parse("Find roads and road stations")
    assert checks.missing("Police station on Ferry Road") == "road station"
    assert checks.missing("station", title="Ferry Road") == "road station"
    assert checks.missing("Ferry Road. Station personnel live here.") == "road station"
    assert checks.missing("Ferry Road; station personnel") == "road station"
    assert checks.missing("An ancient road station is marked here.") is None


@pytest.mark.parametrize(("query", "match", "wrong"), [
    ("Find Red Hill, also known as Mount Jade", "A site on Mount Jade", "Mount Green"),
    ("Find Red Hill, also called Jade", "Red Hill", "Jaded Plateau"),
    ("Find a site also known as Mount Jade", "Mount Jade", "A site on Green Hill"),
    ("查找东村又称青山村", "东村古塔", "A road in Rome"),
    ("寻找又名青山村的东村", "青山村遗迹", "南村"),
    ("查找东村又称青山村", "东村古塔", "青石村"),
])
def test_alias_lookup_requires_a_complete_name(query: str, match: str, wrong: str) -> None:
    checks = Constraints.parse(query)
    assert checks.missing(match) is None and checks.missing(wrong)


def test_question_fragments_are_not_answers_but_catalogue_titles_are(
    sample_sites: list[Site],
) -> None:
    script = Script(SUFFICIENT, {"claims": [
        {"text": "harbor", "sources": ["E1"]},
        {"text": "Eastern harbor", "sources": ["E1"]},
    ]}, {"accepted": [1, 2]})
    result = research(Catalogue([sample_sites]), script, query="Find Eastern harbor")
    assert result.answer == "Eastern harbor〔E1〕" and result.rejected_claims == 1
