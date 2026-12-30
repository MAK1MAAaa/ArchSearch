"""Offline V5 human-review fixtures: no token spending, corpus copies or model calls."""

from __future__ import annotations

import json
import sys
from copy import deepcopy
from dataclasses import asdict
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from archsearch.agentic import AgenticResult, Citation, Evidence
from archsearch.answer_review import main, make_template, score_answers
from archsearch.evaluation import QueryPair, query_contract_hash, run_fingerprint


@pytest.fixture
def report() -> dict[str, Any]:
    pairs = [
        QueryPair("q1", "港口", "Harbor", "places"),
        QueryPair("q2", "建成年代", "Construction date", "period"),
    ]
    sources = [Evidence(
        id=f"E{i}", site_id=f"site{i}", source_id=f"record{i}", title=f"Record {i}",
        uri=f"https://example.test/record{i}", excerpt=f"Original passage {i}",
    ) for i in (1, 2)]
    runs = {}
    for language in ("zh", "en"):
        rows = []
        for pair in pairs:
            result = AgenticResult(evidence=sources, stop_reason="no_evidence")
            if language == "zh" and pair.id == "q1":
                result.answer = "港口。〔E1〕〔E2〕\n年代未知。〔E2〕"
                result.citations = [
                    Citation(claim=text, **source.model_dump()) for text, source in (
                        ("港口。", sources[0]), ("港口。", sources[1]), ("年代未知。", sources[1]),
                    )
                ]
                result.stop_reason = "sufficient"
            rows.append({
                "query_id": pair.id, "query": pair.query_zh if language == "zh" else pair.query_en,
                "error": None,
                "experiment": {**result.model_dump(mode="json"), "method": "agentic"},
            })
        runs[f"agentic_{language}"] = {"mode": "agentic", "language": language, "queries": rows}
    config = {"methods": ["agentic"]}
    return {
        "corpus_sha256": "fixture", "query_contract_sha256": query_contract_hash(pairs),
        "run_sha256": run_fingerprint(runs, config), "experiment_config": config,
        "queries": [asdict(pair) for pair in pairs], "runs": runs,
        "runs_complete": True, "status": "evaluated",
        "qrels": {"confirmed": True, "assessor": "fixture-scorer"},
        "metrics": {name: {"evaluated_queries": 1} for name in runs},
    }


@pytest.fixture
def filled(report: dict[str, Any]) -> dict[str, Any]:
    form = make_template(report)
    form.update(confirmed=True, assessor="fixture-reviewer")
    for row in form["reviews"]:
        answerable = row["query_id"] == "q1"
        row["answerable"] = answerable
        row["required_evidence"] = [
            {"item": "Harbor, record1", "covered": row["language"] == "zh"},
            {"item": "Facility, record2", "covered": False},
        ] if answerable else []
        row["reason"] = "Fixture review of both records."
        for claim in row["claims"]:
            claim["supported"] = len(claim["citations"]) == 2
    return form


def test_metrics_use_sentences_and_separate_languages(
    report: dict[str, Any], filled: dict[str, Any],
) -> None:
    first = filled["reviews"][0]["claims"][0]
    assert len(first["citations"]) == 2
    assert first["citations"][1]["excerpt"] == "Original passage 2"
    metrics = score_answers(report, filled)["metrics"]
    zh, en = metrics["zh"], metrics["en"]
    assert zh["claim_support"] == {"numerator": 1, "denominator": 2, "value": 0.5}
    assert zh["evidence_coverage"] == {"numerator": 1, "denominator": 2, "value": 0.5}
    assert zh["outcomes"]["unsupported_answer"] == 1
    assert zh["failure_examples"][0]["query_id"] == "q1"
    assert en["claim_support"] == {"numerator": 0, "denominator": 0, "value": None}
    assert en["outcomes"]["wrong_refusal"] == en["outcomes"]["correct_refusal"] == 1
    assert en["wrong_refusal_rate"] == {"numerator": 1, "denominator": 1, "value": 1}
    assert en["correct_refusal_rate"] == {"numerator": 1, "denominator": 1, "value": 1}
    assert en["unsupported_answer_rate"]["value"] is None
    assert zh["unsupported_answer_rate"]["value"] == 1
    assert en["evidence_coverage"]["value"] == 0


@pytest.mark.parametrize("missing", [
    "assessor", "confirmed", "supported", "required", "reason", "answerable", "qrels", "metrics",
])
def test_incomplete_reviews_and_missing_qrels_never_score(
    report: dict[str, Any], filled: dict[str, Any], missing: str,
) -> None:
    row = filled["reviews"][0]
    if missing == "assessor":
        filled["assessor"] = " "
    elif missing == "confirmed":
        filled["confirmed"] = False
    elif missing == "supported":
        row["claims"][0]["supported"] = None
    elif missing == "required":
        row["required_evidence"] = []
    elif missing == "reason":
        row["reason"] = " "
    elif missing == "answerable":
        row["answerable"] = None
    elif missing == "qrels":
        report["qrels"]["confirmed"] = False
    else:
        report["metrics"] = None
    summary = score_answers(report, filled)
    assert summary["metrics"] is None and summary["metric_gate_reasons"]


def test_failure_is_recorded_without_counting_as_refusal(report: dict[str, Any]) -> None:
    row = report["runs"]["agentic_en"]["queries"][0]
    row.update(experiment=None, error="timeout")
    report["run_sha256"] = run_fingerprint(report["runs"], report["experiment_config"])
    form = make_template(report)
    summary = score_answers(report, form)
    assert summary["metrics"] is None
    assert summary["run_failures"] == [{
        "query_id": "q1", "language": "en", "query": "Harbor", "error": "timeout",
        "stop_reason": "failed",
    }]


@pytest.mark.parametrize("bad", ["edited", "stale", "omitted", "foreign", "invalid", "mismatch"])
def test_reject_changed_or_invalid_sources_and_labels(
    report: dict[str, Any], filled: dict[str, Any], bad: str,
) -> None:
    row = filled["reviews"][0]
    trace = report["runs"]["agentic_zh"]["queries"][0]["experiment"]
    if bad == "edited":
        row["claims"][0]["citations"][0]["excerpt"] = "edited quotation"
    elif bad == "stale":
        report["experiment_config"]["model"] = "new model"
    elif bad == "omitted":
        filled["reviews"].pop()
    elif bad == "foreign":
        report["corpus_sha256"] = "another corpus"
    elif bad == "invalid":
        row["claims"][0]["supported"] = 1
    else:
        trace["citations"][0]["excerpt"] = "unverified text"
        report["run_sha256"] = run_fingerprint(report["runs"], report["experiment_config"])
    with pytest.raises((ValueError, ValidationError)):
        score_answers(report, filled)


def test_cli_reuses_same_inference_after_offline_rescore_and_preserves_inputs(
    report: dict[str, Any], filled: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = deepcopy(report)
    original.update(metrics=None, qrels={"confirmed": False}, status="awaiting_manual_judgments")
    source = tmp_path / "report.json"
    source.write_text(json.dumps(original), encoding="utf-8")
    path = tmp_path / "blank.json"
    monkeypatch.setattr(sys, "argv", ["answer_review", str(source), "--output", str(path)])
    main()
    assert json.loads(path.read_bytes()) == make_template(report)
    with pytest.raises(SystemExit):
        main()
    reviewed = tmp_path / "reviewed.json"
    reviewed.write_text(json.dumps(filled), encoding="utf-8")
    scored = tmp_path / "scored.json"
    scored.write_text(json.dumps(report), encoding="utf-8")
    for output in (scored, reviewed):
        before = output.read_bytes()
        monkeypatch.setattr(sys, "argv", [
            "answer_review", str(scored), "--review", str(reviewed), "--output", str(output),
        ])
        with pytest.raises(SystemExit):
            main()
        assert output.read_bytes() == before
    summary = tmp_path / "summary.json"
    monkeypatch.setattr(sys, "argv", [
        "answer_review", str(scored), "--review", str(reviewed), "--output", str(summary),
    ])
    main()
    assert json.loads(summary.read_bytes())["metrics"]["zh"]["claim_support"]["value"] == 0.5
