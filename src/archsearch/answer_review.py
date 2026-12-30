"""Prepare and score human checks of frozen Agentic RAG answers without running a model."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, ValidationError

from archsearch.agentic import AgenticResult
from archsearch.evaluation import QueryPair, query_contract_hash, run_fingerprint

_LANGUAGES = ("zh", "en")
_GUIDE = (
    "逐题核对原文。answerable 表示凭当前语料能否完整作答，不能仅依据本次检索推断。"
    "逐条填 supported，表示这些引用能否共同支持整条陈述。"
    "在 required_evidence 列出每项必要事实及其出处，covered 表示回答是否有据地覆盖该项。"
    "无可用事实且不可答时可填空列表 []。所有判断填 true 或 false，reason 写明判断依据。"
    "核对全部中英文回答后填写 assessor 并将 confirmed 设为 true。不要改动原始问题、回答与引用。"
)


class _Required(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    item: str
    covered: bool | None


class _Decision(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    answerable: bool | None
    required_evidence: list[_Required]
    reason: str
    supported: list[bool | None]

    def complete(self) -> bool:
        return (
            self.answerable is not None and bool(self.reason.strip())
            and (not self.answerable or bool(self.required_evidence))
            and all(item.item.strip() and item.covered is not None
                    for item in self.required_evidence)
            and None not in self.supported
        )


def _answer(row: dict[str, Any], language: str) -> dict[str, Any]:
    trace = row["experiment"]
    if trace is None and row["error"]:
        result = AgenticResult(stop_reason="failed", error=row["error"])
    else:
        if (not isinstance(trace, dict) or trace.get("method") != "agentic"
                or not {"answer", "citations", "evidence", "error", "stop_reason"} <= trace.keys()):
            raise ValueError("V5 报告缺少原始研究记录。")
        result = AgenticResult.model_validate(trace, strict=True)

    # The same sentence may have several citations or occur twice. Follow the exact
    # answer markers, rather than deduplicating by sentence text or counting references.
    evidence = {item.id: item.model_dump() for item in result.evidence}
    if len(evidence) != len(result.evidence):
        raise ValueError("研究记录中发现重复证据编号。")
    citations = iter(result.citations)
    claims = []
    for line in (result.answer or "").splitlines():
        text, _, markers = line.partition("〔")
        ids = re.findall(r"〔(E[1-9][0-9]*)〕", "〔" + markers)
        if not text or not ids or line != text + "".join(f"〔{key}〕" for key in ids):
            raise ValueError("回答中有无法对应原文的陈述。")
        sources = []
        for key in ids:
            ref = next(citations, None)
            if (ref is None or ref.claim != text or ref.id != key or not ref.excerpt.strip()
                    or evidence.get(key) != ref.model_dump(exclude={"claim"})):
                raise ValueError("回答引用与冻结证据不一致。")
            sources.append(evidence[key])
        claims.append({"text": text, "citations": sources, "supported": None})
    if next(citations, None) is not None:
        raise ValueError("研究记录存在未关联回答的引用。")
    cited = {ref.id for ref in result.citations}
    return {
        "language": language, "query_id": row["query_id"], "query": row["query"],
        "answer": result.answer, "claims": claims,
        "other_evidence": [source for key, source in evidence.items() if key not in cited],
        "stop_reason": result.stop_reason, "error": row["error"] or result.error,
        "gaps": result.gaps, "answerable": None, "reason": "",
        "required_evidence": [{"item": "", "covered": None}],
    }


def make_template(report: dict[str, Any]) -> dict[str, Any]:
    """Bind the form to frozen retrieval, generation, corpus and question identities."""
    if report["run_sha256"] != run_fingerprint(report["runs"], report["experiment_config"]):
        raise ValueError("评测记录与运行指纹不符。")
    pairs = report["queries"]
    if not pairs or len(pairs) != len({pair["id"] for pair in pairs}):
        raise ValueError("报告中的配对查询缺失或重复。")
    contract = query_contract_hash([QueryPair(**pair) for pair in pairs])
    if contract != report["query_contract_sha256"]:
        raise ValueError("配对查询与冻结查询契约不符。")
    rows = []
    for language in _LANGUAGES:
        run = report["runs"].get(f"agentic_{language}")
        if not run or run["mode"] != "agentic" or run["language"] != language:
            raise ValueError("需要同时包含中英文 agentic 运行的评测报告。")
        for row, pair in zip(run["queries"], pairs, strict=True):
            if row["query_id"] != pair["id"] or row["query"] != pair[f"query_{language}"]:
                raise ValueError("研究记录与双语问题不匹配。")
            rows.append(_answer(row, language))
    return {
        "run_sha256": report["run_sha256"], "corpus_sha256": report["corpus_sha256"],
        "query_contract_sha256": report["query_contract_sha256"], "instructions": _GUIDE,
        "assessor": "", "confirmed": False, "reviews": rows, "metrics": None,
    }


def _ratio(numerator: int, denominator: int) -> dict[str, int | float | None]:
    return {
        "numerator": numerator, "denominator": denominator,
        "value": numerator / denominator if denominator else None,
    }


def _summary(rows: list[tuple[dict[str, Any], _Decision]]) -> dict[str, Any]:
    claims = [verdict for _, review in rows for verdict in review.supported]
    necessary = [item.covered for _, review in rows for item in review.required_evidence]
    counts: Counter[str] = Counter()
    examples = []
    for row, review in rows:
        if row["error"]:
            category = "failed"
        elif not row["answer"]:
            category = "wrong_refusal" if review.answerable else "correct_refusal"
        elif False in review.supported:
            category = "unsupported_answer"
        elif any(not item.covered for item in review.required_evidence):
            category = "missing_evidence"
        else:
            category = "supported_answer"
        counts[category] += 1
        if category not in {"supported_answer", "correct_refusal"}:
            examples.append({
                "query_id": row["query_id"], "query": row["query"], "category": category,
                "stop_reason": row["stop_reason"], "error": row["error"], "reason": review.reason,
            })
    answerable = sum(review.answerable is True for _, review in rows)
    return {
        "queries": len(rows),
        "claim_support": _ratio(claims.count(True), len(claims)),
        "evidence_coverage": _ratio(necessary.count(True), len(necessary)),
        "correct_refusal_rate": _ratio(counts["correct_refusal"], len(rows) - answerable),
        "wrong_refusal_rate": _ratio(counts["wrong_refusal"], answerable),
        "unsupported_answer_rate": _ratio(
            counts["unsupported_answer"], sum(bool(row["answer"]) for row, _ in rows),
        ),
        "outcomes": {key: counts[key] for key in (
            "supported_answer", "correct_refusal", "wrong_refusal", "unsupported_answer",
            "missing_evidence", "failed",
        )},
        "failure_examples": examples,
    }


def score_answers(report: dict[str, Any], review: dict[str, Any]) -> dict[str, Any]:
    expected = make_template(report)
    assessor, confirmed = review["assessor"], review["confirmed"]
    if not isinstance(assessor, str) or type(confirmed) is not bool:
        raise ValueError("回答核验人或确认状态格式错误。")
    # Only the fields assigned to a human may differ from the source form.
    expected.update(assessor=assessor, confirmed=confirmed)
    groups: dict[str, list[tuple[dict[str, Any], _Decision]]] = {"zh": [], "en": []}
    incomplete = 0
    for row, original in zip(review["reviews"], expected["reviews"], strict=True):
        for key in ("answerable", "required_evidence", "reason"):
            original[key] = row[key]
        for claim, source in zip(row["claims"], original["claims"], strict=True):
            source["supported"] = claim["supported"]
        decision = _Decision(
            answerable=row["answerable"], required_evidence=row["required_evidence"],
            reason=row["reason"], supported=[item["supported"] for item in row["claims"]],
        )
        if not decision.complete():
            incomplete += 1
        items = [item.item.strip() for item in decision.required_evidence if item.item.strip()]
        if len(set(items)) != len(items):
            raise ValueError("同一回答的必要证据项不能重复。")
        if not decision.supported and any(item.covered for item in decision.required_evidence):
            raise ValueError("无回答时不能标记为已覆盖必要证据。")
        groups[original["language"]].append((original, decision))
    if expected != review:
        raise ValueError("核验表与冻结运行不匹配，请勿修改原文、回答或引用。")

    failures = [
        {k: row[k] for k in ("language", "query_id", "query", "error", "stop_reason")}
        for row in expected["reviews"] if row["error"] is not None
    ]
    reasons = []
    if incomplete:
        reasons.append(f"仍有 {incomplete} 条回答未完成人工核验。")
    if not confirmed or not assessor.strip():
        reasons.append("回答核验尚未填写核验人并人工确认。")
    qrels = report["qrels"]
    metrics = report.get("metrics")
    if (failures or report.get("runs_complete") is not True or report.get("status") != "evaluated"
            or qrels.get("confirmed") is not True or not (qrels.get("assessor") or "").strip()
            or not isinstance(metrics, dict)
            or not all(metrics.get(f"agentic_{lang}") for lang in _LANGUAGES)):
        reasons.append("须先完成检索运行及人工相关性标注，并对原报告离线复算。")
    return {
        "run_sha256": expected["run_sha256"], "assessor": assessor, "confirmed": confirmed,
        "metric_gate_reasons": reasons, "run_failures": failures,
        "metrics": None if reasons else {lang: _summary(rows) for lang, rows in groups.items()},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="离线生成或汇总 Agentic RAG 人工核验表")
    parser.add_argument("report", type=Path, help="包含中英文 agentic 运行的评测报告")
    parser.add_argument("--output", type=Path, required=True, help="新建的核验表或结果文件")
    parser.add_argument("--review", type=Path, help="已填写的人工核验表")
    args = parser.parse_args()
    try:
        report = json.loads(args.report.read_bytes())
        result = (score_answers(report, json.loads(args.review.read_bytes()))
                  if args.review else make_template(report))
        text = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
        args.output.parent.mkdir(exist_ok=True, parents=True)
        with args.output.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(text + "\n")
    except FileExistsError:
        parser.error("输出文件已存在，请换用新路径，以免覆盖报告或标注。")
    except (ValidationError, KeyError, TypeError, AttributeError, RecursionError):
        parser.error("报告或人工核验表格式无效，请检查字段和取值类型。")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"已写入{args.output}")
    for reason in result.get("metric_gate_reasons", []):
        print(reason)


if __name__ == "__main__":
    main()
