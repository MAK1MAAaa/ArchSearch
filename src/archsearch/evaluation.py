"""Reproducible paired-language runs with a strict manual-judgment gate."""

from __future__ import annotations

import hashlib
import json
import math
import platform
import re
import statistics
import subprocess
import unicodedata
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter
from typing import Any, Literal

from archsearch import __version__
from archsearch.agentic import MAX_ROUNDS, AgenticResult, validate_citations
from archsearch.config import DATA_DIR, MODEL_ID, MODEL_REVISION, TEXT_VERSION
from archsearch.corpus import load_corpus
from archsearch.domain import Site
from archsearch.experiments import (
    EVAL_DIALOG_METHODS,
    EXPANDED_METHODS,
    METHODS,
    V4_STACK_METHODS,
    V5_STACK_METHODS,
    ZH_ONLY_METHODS,
    Dialogue,
    EvaluationMethod,
    Experiments,
    Method,
    uses_reranker,
    uses_v3_stack,
)
from archsearch.index import IndexUnavailable, SemanticIndex, document_contract
from archsearch.llm import RESEARCH_MAX_ATTEMPTS, RESEARCH_MAX_SECONDS, is_local_model
from archsearch.routing import route_reason
from archsearch.search import (
    BM25_B,
    BM25_K1,
    RERANK_LIMIT,
    RRF_K,
    TOKENIZER_VERSION,
    SearchEngine,
    SearchRequest,
)

Mode = Literal["bm25", "semantic"]
Language = Literal["zh", "en"]
RUNS: tuple[tuple[Mode, Language], ...] = (
    ("bm25", "zh"),
    ("bm25", "en"),
    ("semantic", "zh"),
    ("semantic", "en"),
)
Rankings = Mapping[str, Mapping[str, Sequence[str]]]
WARMUP_QUERY = "ancient places"
EXTRA_METHODS = tuple(method for method in METHODS if method not in {"bm25", "semantic"})
V4_ROUTING = "structure-v1"
ROUTED_METHODS = frozenset({"decompose", "adaptive", *V4_STACK_METHODS, "joint_v3"})
ANSWER_METHODS = frozenset({"agentic_single", "agentic"})
V5_POLICY = "verify-first-v1"


def _conditions(
    include: Sequence[str], *, expanded: bool = False, zh_rerank_ablation: bool = False,
    v4_ablation: bool = False, v5_ablation: bool = False,
) -> list[tuple[EvaluationMethod, Language]]:
    if set(include) - set(EXTRA_METHODS):
        raise ValueError("扩展实验方法无效。")
    if v5_ablation and not expanded:
        raise ValueError("--v5-ablation 须同时指定 --expansions 冻结译文。")
    if v4_ablation and not expanded:
        raise ValueError("--v4-ablation 须同时指定 --expansions 冻结译文。")
    if zh_rerank_ablation and not expanded:
        raise ValueError("--zh-rerank-ablation 须同时指定 --expansions 冻结译文。")
    selected = set(include)
    if expanded:
        selected.add("hybrid")
    if zh_rerank_ablation:
        selected.add("rerank")
    if v4_ablation:
        selected.update(("decompose", "adaptive"))
    if v5_ablation:
        selected.discard("agentic")  # Run it once as the final paired V5 control.
    conditions: list[tuple[EvaluationMethod, Language]] = list(RUNS)
    for method in EXTRA_METHODS:
        if method in selected:
            conditions.extend(((method, "zh"), (method, "en")))
    if expanded:
        for variant in EXPANDED_METHODS:
            conditions.extend(((variant, "zh"), (variant, "en")))
    if zh_rerank_ablation:
        for policy in ZH_ONLY_METHODS:
            conditions.extend(((policy, "zh"), (policy, "en")))
    if v4_ablation:
        for stack in V4_STACK_METHODS:
            conditions.extend(((stack, "zh"), (stack, "en")))
    if v5_ablation:
        for strategy in V5_STACK_METHODS:
            conditions.extend(((strategy, "zh"), (strategy, "en")))
    return conditions


def _uses_translation(mode: EvaluationMethod, language: Language, v5_ablation: bool) -> bool:
    zh_only = mode in ZH_ONLY_METHODS or uses_v3_stack(mode, v5_ablation)
    return mode in EXPANDED_METHODS or (language == "zh" and zh_only)


def _answer_mismatch(
    rankings: Rankings, name: str, run: dict[str, Any], *, v5_ablation: bool,
) -> str | None:
    single = run["mode"] == "agentic_single"
    base = "rerank_zh_only" if v5_ablation else "hybrid"
    controls = rankings.get(f"{base}_{run['language']}")
    for row in run["queries"]:
        trace = row["experiment"]
        rounds = trace["rounds"]
        if (not 1 <= len(rounds) <= (1 if single else MAX_ROUNDS)
                or rounds[0]["queries"] != [row["query"]]):
            return f"{name} 的首轮查询或核验轮数不一致。"
        for previous, step in zip(rounds[:-1], rounds[1:], strict=True):
            if (previous["decision"] != "follow_up" or not previous["gaps"]
                    or not 1 <= len(step["queries"]) <= 2):
                return f"{name} 出现未记录证据缺口的补查或无效查询。"
        result = AgenticResult.model_validate(trace, strict=True)
        verified = set(result.rounds[-1].verified_ids)
        phases = [call["phase"] for call in trace["calls"]]
        # Key retries repeat the current phase and consume the same request allowance.
        checks = phases.count("verification")
        generations = phases.count("generation")
        audits = phases.count("attribution")
        expected = (["verification"] * checks + ["generation"] * generations
                    + ["attribution"] * audits)
        if (type(trace["attempts"]) is not int or trace["attempts"] != len(phases)
                or len(phases) > RESEARCH_MAX_ATTEMPTS or checks >= RESEARCH_MAX_ATTEMPTS
                or trace["retrieval_attempts"] != checks or phases != expected
                or (phases and not checks) or bool(generations) != bool(verified)
                or (audits and not generations) or (result.answer is not None and not audits)):
            return f"{name} 的检索与回答调用记录不一致。"
        if (not validate_citations(result)
                or not verified.issubset(item.id for item in result.evidence)
                or any(ref.id not in verified for ref in result.citations)):
            return f"{name} 的回答引用与末轮核验证据不一致。"
        key = row["query_id"]
        if len(rounds) == 1 and controls is not None and rankings[name][key] != controls[key]:
            return f"{name} 的单轮检索排名与 {base} 不一致。"
    return None


def _ablation_mismatch(
    rankings: Rankings, runs: dict[str, Any], config: dict[str, Any] | None,
) -> str | None:
    # These independently timed controls differ only in their experiment labels.
    for policy, reference in (
        ("hybrid_zh_only_zh", "hybrid_xlang_zh"),
        ("hybrid_zh_only_en", "hybrid_en"),
        ("rerank_zh_only_en", "rerank_en"),
    ):
        if policy in rankings and rankings[policy] != rankings[reference]:
            return f"相同检索条件下的排名不一致，请检查 {policy} 与 {reference}。"
    # Legacy snapshots planned before verification and may include initial subqueries.
    if config and "v5_policy" in config:
        budget = config["dialogue"]
        if (budget["max_attempts"] != RESEARCH_MAX_ATTEMPTS or budget["max_rounds"] != MAX_ROUNDS
                or budget["max_seconds"] != RESEARCH_MAX_SECONDS):
            return "V5 核验预算不一致。"
        for name, run in runs.items():
            if run["mode"] in ANSWER_METHODS:
                mismatch = _answer_mismatch(
                    rankings, name, run, v5_ablation=config.get("v5_ablation", False),
                )
                if mismatch:
                    return mismatch
    # Older V4 reports used the model itself as the router.
    if not config or "v4_routing" not in config:
        return None
    for name, run in runs.items():
        mode = run["mode"]
        if mode not in ROUTED_METHODS:
            continue
        forced = mode in ("decompose", "decompose_v3")
        stacked = uses_v3_stack(mode, config.get("v5_ablation", False))
        base = "rerank_zh_only" if stacked else "hybrid"
        controls = rankings.get(f"{base}_{run['language']}")
        for row in run["queries"]:
            trace = row["experiment"]
            reason = "forced" if forced else route_reason(row["query"])
            stop = trace["stop_reason"]
            if trace.get("route_reason") != reason or stop not in ("direct", "decomposed"):
                return f"{name} 的路由记录与查询不一致。"
            if reason == "single_intent":
                if stop != "direct" or trace["attempts"] != 0 or trace["calls"] != []:
                    return f"{name} 的单意图查询必须直接检索且不调用规划模型。"
            elif trace["attempts"] < 1 or (forced and stop != "decomposed"):
                return f"{name} 的查询拆解记录不完整。"
            rounds = trace["rounds"]
            if (len(rounds) != 1 or rounds[0]["queries"][:1] != [row["query"]]
                    or (len(rounds[0]["queries"]) == 1) != (stop == "direct")
                    or trace["attempts"] != len(trace["calls"])):
                return f"{name} 的检索轮次或调用次数与路由不一致。"
            key = row["query_id"]
            if stop == "direct" and controls is not None and rankings[name][key] != controls[key]:
                return f"{name} 的直接检索排名与 {base} 不一致。"
    return None


def _p95(values: Sequence[float]) -> float | None:
    return sorted(values)[math.ceil(len(values) * 0.95) - 1] if values else None


def _mean_cost(traces: list[dict[str, Any]], field: str) -> float | None:
    costs = [trace[field] for trace in traces]
    return statistics.mean(costs) if costs and None not in costs else None


@dataclass(frozen=True)
class QueryPair:
    id: str
    query_zh: str
    query_en: str
    topic: str


def query_contract_hash(pairs: Sequence[QueryPair]) -> str:
    """Bind judgments to exact paired intents and the fixed evaluation request."""
    contract = {
        "schema_version": 2,
        "queries": [
            {"id": pair.id, "query_zh": pair.query_zh, "query_en": pair.query_en} for pair in pairs
        ],
        "filters": {"type": None, "country": None, "region": None},
        "limit": 10,
    }
    encoded = json.dumps(contract, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def load_queries(path: Path = DATA_DIR / "queries.json") -> list[QueryPair]:
    """Load a 20-pair development set or a 40-pair held-out set."""
    payload = json.loads(path.read_text("utf-8"))
    records = payload.get("queries") if isinstance(payload, dict) else None
    if not isinstance(records, list) or len(records) not in (20, 40):
        raise ValueError("评价查询文件必须包含20或40条中英配对查询。")
    pairs = []
    seen = set()
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("评价查询必须是对象。")
        values = [record.get(key) for key in ("id", "query_zh", "query_en", "topic")]
        if any(not isinstance(value, str) or not value.strip() for value in values):
            raise ValueError("每条查询必须有非空ID、中英文文本和主题。")
        pair = QueryPair(*(str(value).strip() for value in values))
        if pair.id in seen:
            raise ValueError(f"评价查询ID重复：{pair.id}")
        seen.add(pair.id)
        pairs.append(pair)
    return pairs


def _translations(
    data: dict[str, Any], pairs: Sequence[QueryPair],
) -> dict[tuple[str, Language], str]:
    """Bind a single frozen target-language query to each source query, across all arms."""
    if (not isinstance(data, dict)
            or set(data) != {"query_contract_sha256", "generator", "queries"}
            or data.get("query_contract_sha256") != query_contract_hash(pairs)
            or not isinstance(data.get("generator"), str) or not data["generator"].strip()
            or not isinstance(data.get("queries"), list) or len(data["queries"]) != len(pairs)):
        raise ValueError("跨语言扩展文件与当前查询契约不匹配或缺少生成来源。")
    by_id = {pair.id: pair for pair in pairs}
    result: dict[tuple[str, Language], str] = {}
    directions: tuple[tuple[Language, str, str], ...] = (
        ("zh", "zh_to_en", "[A-Za-z]"), ("en", "en_to_zh", "[\u3400-\u9fff]"),
    )
    for row in data["queries"]:
        if (not isinstance(row, dict) or set(row) != {"id", "zh_to_en", "en_to_zh"}
                or not isinstance(row["id"], str) or row["id"] not in by_id
                or (row["id"], "zh") in result):
            raise ValueError("跨语言扩展须逐题提供两种译文，查询 ID 不得重复或缺失。")
        pair = by_id[row["id"]]
        for language, key, pattern in directions:
            value = row[key]
            source = pair.query_zh if language == "zh" else pair.query_en
            if (not isinstance(value, str) or value != value.strip() or len(value) > 500
                    or not value.isprintable() or not re.search(pattern, value)
                    or unicodedata.normalize("NFKC", value).casefold()
                    == unicodedata.normalize("NFKC", source).casefold()):
                raise ValueError(f"跨语言译文无效或与原查询重复：{pair.id}/{key}")
            result[pair.id, language] = value
    return result


def query_metrics(
    ranked_ids: Sequence[str], judgments: Mapping[str, int]
) -> dict[str, float | None]:
    """Recall uses judged relevant documents only; nDCG uses gains 2**grade-1."""
    if len(set(ranked_ids)) != len(ranked_ids):
        raise ValueError("排名中不得重复出现同一资料。")
    relevant_count = sum(grade > 0 for grade in judgments.values())
    if not relevant_count:
        return {"recall_at_5": None, "ndcg_at_10": None}
    recall = sum(judgments.get(site_id, 0) > 0 for site_id in ranked_ids[:5]) / relevant_count
    dcg = sum(
        (2 ** judgments.get(site_id, 0) - 1) / math.log2(rank + 2)
        for rank, site_id in enumerate(ranked_ids[:10])
    )
    ideal = sum(
        (2**grade - 1) / math.log2(rank + 2)
        for rank, grade in enumerate(sorted(judgments.values(), reverse=True)[:10])
    )
    return {"recall_at_5": recall, "ndcg_at_10": dcg / ideal}


def build_pool(rankings: Rankings, query_ids: Sequence[str]) -> dict[str, set[str]]:
    """Pool the top ten of every run without inventing relevance labels."""
    return {
        query_id: {
            site_id for queries in rankings.values() for site_id in queries.get(query_id, [])[:10]
        }
        for query_id in query_ids
    }


def validate_qrels(
    payload: Mapping[str, Any],
    *,
    corpus_sha256: str,
    query_contract_sha256: str,
    query_ids: Sequence[str],
    site_ids: set[str],
    pool: Mapping[str, set[str]],
) -> tuple[dict[str, dict[str, int]], list[str]]:
    """Reject bad provenance; unconfirmed or incomplete labels stay unscored."""
    allowed_fields = {
        "confirmed",
        "assessor",
        "corpus_sha256",
        "query_contract_sha256",
        "instructions",
        "scope",
        "judgments",
    }
    if unknown_fields := set(payload) - allowed_fields:
        raise ValueError(f"qrels包含未知字段：{', '.join(sorted(unknown_fields))}")
    if payload.get("corpus_sha256") != corpus_sha256:
        raise ValueError("标注语料校验和不匹配，请基于当前语料重新标注。")
    if payload.get("query_contract_sha256") != query_contract_sha256:
        raise ValueError("标注查询或过滤契约校验和不匹配，请基于当前查询重新标注。")
    records = payload.get("judgments")
    if not isinstance(records, list):
        raise ValueError("qrels.judgments必须是列表。")
    allowed_queries = set(query_ids)
    judgments: dict[str, dict[str, int]] = {query_id: {} for query_id in query_ids}
    seen: set[tuple[str, str]] = set()
    for item in records:
        if not isinstance(item, dict):
            raise ValueError("每条标注必须是对象。")
        if unknown_fields := set(item) - {"query_id", "site_id", "relevance", "evidence"}:
            raise ValueError(f"标注包含未知字段：{', '.join(sorted(unknown_fields))}")
        query_id, site_id = item.get("query_id"), item.get("site_id")
        if not isinstance(query_id, str) or query_id not in allowed_queries:
            raise ValueError(f"未知评价查询ID：{query_id}")
        if not isinstance(site_id, str) or site_id not in site_ids:
            raise ValueError(f"未知资料ID：{site_id}")
        pair = (query_id, site_id)
        if pair in seen:
            raise ValueError(f"重复标注：{query_id}/{site_id}")
        seen.add(pair)
        grade = item.get("relevance")
        if grade is None:
            continue
        if type(grade) is not int or grade not in (0, 1, 2):
            raise ValueError(f"相关程度必须为0、1、2或待标注null：{query_id}/{site_id}")
        evidence = item.get("evidence")
        if not isinstance(evidence, str) or not evidence.strip():
            raise ValueError(f"已评分标注缺少判断依据：{query_id}/{site_id}")
        judgments[query_id][site_id] = grade
    reasons = []
    if payload.get("confirmed") is not True:
        reasons.append("标注尚未由人工设置confirmed=true。")
    assessor = payload.get("assessor")
    if not isinstance(assessor, str) or not assessor.strip():
        reasons.append("尚未填写人工标注者assessor。")
    missing_queries = [query_id for query_id in query_ids if not judgments[query_id]]
    if missing_queries:
        reasons.append(f"仍有{len(missing_queries)}个查询没有人工判定。")
    missing_pool = sum(
        len(site_set - judgments[query_id].keys()) for query_id, site_set in pool.items()
    )
    if missing_pool:
        reasons.append(f"各组前十条结果合并后仍有{missing_pool}对查询与资料未判定。")
    return judgments, reasons


def score_rankings(
    rankings: Rankings, judgments: Mapping[str, Mapping[str, int]], query_ids: Sequence[str]
) -> dict[str, Any]:
    """Compute per-query and macro metrics after the caller validates the pool."""
    results = {}
    for run_id, query_rankings in rankings.items():
        per_query = {
            query_id: query_metrics(query_rankings.get(query_id, []), judgments[query_id])
            for query_id in query_ids
        }
        recall_values = [
            value for item in per_query.values() if (value := item["recall_at_5"]) is not None
        ]
        ndcg_values = [
            value for item in per_query.values() if (value := item["ndcg_at_10"]) is not None
        ]
        results[run_id] = {
            "recall_at_5": statistics.mean(recall_values) if recall_values else None,
            "ndcg_at_10": statistics.mean(ndcg_values) if ndcg_values else None,
            "evaluated_queries": len(recall_values),
            "queries_without_judged_relevant": len(query_ids) - len(recall_values),
            "per_query": per_query,
        }
    return results


def comparison_rows(
    metrics: dict[str, Any] | None, runs: dict[str, Any],
) -> list[dict[str, Any]] | None:
    """Use the frozen retrieval timings, keeping answer generation separate."""
    if metrics is None:
        return None
    rows = []
    for run_id, run in runs.items():
        method = run["mode"]
        traces = (
            [row["experiment"] for row in run["queries"]] if method in EVAL_DIALOG_METHODS else []
        )
        row = {
            "method": method,
            "language": run["language"],
            "recall_at_5": metrics[run_id]["recall_at_5"],
            "ndcg_at_10": metrics[run_id]["ndcg_at_10"],
            "evaluated_queries": metrics[run_id]["evaluated_queries"],
            "p95_elapsed_ms": run["p95_elapsed_ms"],
            "api_cost_per_query_usd": (
                _mean_cost(traces, "retrieval_cost_usd") if method in EVAL_DIALOG_METHODS else 0.0
            ),
        }
        if method in ANSWER_METHODS:
            row["end_to_end_p95_ms"] = _p95([trace["elapsed_ms"] for trace in traces])
            row["total_api_cost_per_query_usd"] = _mean_cost(traces, "api_cost_usd")
        rows.append(row)
    return rows


def gated_metrics(
    rankings: Rankings,
    *,
    qrels_payload: Mapping[str, Any] | None,
    corpus_sha256: str,
    query_contract_sha256: str,
    query_ids: Sequence[str],
    site_ids: set[str],
    runs_complete: bool = True,
) -> tuple[dict[str, Any] | None, list[str]]:
    """Never publish relevance metrics for machine-generated or partial labels."""
    if qrels_payload is None:
        reasons = ["尚未提供人工相关性标注；已生成标注池与空白模板。"]
        if not runs_complete:
            reasons.append("至少一组实验未完成，请查看各组错误、模型状态与停止原因。")
        return None, reasons
    judgments, reasons = validate_qrels(
        qrels_payload,
        corpus_sha256=corpus_sha256,
        query_contract_sha256=query_contract_sha256,
        query_ids=query_ids,
        site_ids=site_ids,
        pool=build_pool(rankings, query_ids),
    )
    if not runs_complete:
        reasons.append("至少一组实验未完成，请检查各组错误，不能发布完整对照指标。")
    return (None, reasons) if reasons else (score_rankings(rankings, judgments, query_ids), [])


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=f".{path.name}.archsearch-",
            suffix=".tmp",
            delete=False,
        ) as stream:
            temporary = Path(stream.name)
            json.dump(payload, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def corpus_contract_hash(sites: list[Site]) -> str:
    """Bind relevance judgments to the complete merged records, including stage evidence."""
    return hashlib.sha256(json.dumps(
        [site.model_dump(mode="json") for site in sites],
        sort_keys=True, ensure_ascii=False, separators=(",", ":"),
    ).encode("utf-8")).hexdigest()


def _runtime_metadata() -> dict[str, Any]:
    """Record the execution environment without user, host or filesystem identifiers."""
    root = Path(__file__).resolve().parents[2]
    git_head = None
    if (root / ".git").exists():
        try:
            git_head = subprocess.check_output(
                ["git", "rev-parse", "--verify", "HEAD"], cwd=root,
                text=True, stderr=subprocess.DEVNULL, timeout=2,
            ).strip()
        except (OSError, subprocess.SubprocessError):
            pass
    packages: dict[str, str | None] = {}
    for name in ("numpy", "torch", "sentence-transformers"):
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            packages[name] = None
    return {
        "archsearch": __version__,
        "git_head": git_head,
        "python": platform.python_version(),
        "system": platform.system(),
        "release": platform.release(),
        "architecture": platform.machine(),
        "device": "cpu",
        "packages": packages,
    }


def run_fingerprint(runs: dict[str, Any], config: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(
        [config, runs], sort_keys=True, ensure_ascii=False, allow_nan=False,
        separators=(",", ":"),
    ).encode("utf-8")).hexdigest()


def _read_object(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_bytes())
    if not isinstance(data, dict):
        raise ValueError("评测文件必须为 JSON 对象。")
    return data


def _label_metadata(path: Path | None, payload: dict[str, Any] | None) -> dict[str, Any]:
    digest = None
    if payload is not None:
        digest = hashlib.sha256(json.dumps(
            payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
        ).encode("utf-8")).hexdigest()
    return {
        "path": str(path) if path is not None else None,
        "confirmed": payload is not None and payload.get("confirmed") is True,
        "assessor": payload.get("assessor") if payload is not None else None,
        "sha256": digest,
    }


def source_fields(site: Site) -> dict[str, str]:
    return {
        "site_id": site.id, "title": site.title, "description": site.description,
        "details": site.details, "source_uri": site.source_uri,
    }


def verified_pool(
    report: dict[str, Any], raw: dict[str, Any], pairs: list[QueryPair],
    sites: dict[str, Site], contract: dict[str, str],
) -> tuple[dict[str, set[str]], Rankings]:
    """Reconcile the two independently replaced files before accepting any judgments."""
    for data in (report, raw):
        if any(data[key] != digest for key, digest in contract.items()):
            raise ValueError("评价文件与当前语料或查询不匹配。")
    if report["queries"] != [asdict(pair) for pair in pairs]:
        raise ValueError("评价查询已经变化。")
    runs = report["runs"]
    config = report.get("experiment_config")
    conditions: Sequence[tuple[EvaluationMethod, Language]] = RUNS
    translations: dict[tuple[str, Language], str] = {}
    v5 = False
    if config is not None:
        methods = config["methods"]
        if "expansions" in config:
            translations = _translations(config["expansions"], pairs)
        ablation = config.get("zh_rerank_ablation", False)
        if not isinstance(ablation, bool):
            raise ValueError("中文扩展重排消融配置无效。")
        v4 = config.get("v4_ablation", False)
        if not isinstance(v4, bool) or (v4 and (not ablation or "v4_routing" not in config)):
            raise ValueError("V4 消融配置无效。")
        if "v4_routing" in config and config["v4_routing"] != V4_ROUTING:
            raise ValueError("V4 路由版本无效。")
        v5 = config.get("v5_ablation", False)
        if not isinstance(v5, bool) or (v5 and (not v4 or "v5_policy" not in config)):
            raise ValueError("V5 消融配置无效。")
        if "v5_policy" in config and config["v5_policy"] != V5_POLICY:
            raise ValueError("V5 核验策略无效。")
        variants: tuple[str, ...] = (*EXPANDED_METHODS, *ZH_ONLY_METHODS, *V4_STACK_METHODS)
        if v5:
            variants = (*variants, *V5_STACK_METHODS)
        conditions = _conditions(
            [m for m in methods[2:] if m not in variants],
            expanded=bool(translations), zh_rerank_ablation=ablation, v4_ablation=v4,
            v5_ablation=v5,
        )
        if methods != [mode for mode, lang in conditions if lang == "zh"]:
            raise ValueError("评测组缺失、重复或顺序无效。")
        if report["run_sha256"] != run_fingerprint(runs, config):
            raise ValueError("实验记录与运行指纹不符。")
    elif "run_sha256" in report:
        raise ValueError("实验配置缺失。")
    if report.get("run_sha256") != raw.get("run_sha256"):
        raise ValueError("候选池与运行快照不一致。")
    required = {f"{mode}_{language}" for mode, language in conditions}
    if report["runs_complete"] is not True or set(runs) != required:
        raise ValueError("评测实验组或语言缺失，或实验尚未完整运行。")
    rankings: dict[str, dict[str, list[str]]] = {}
    for name, run in runs.items():
        language = run["language"]
        if language not in ("zh", "en") or name != f"{run['mode']}_{language}":
            raise ValueError("检索条件不匹配。")
        rankings[name] = {}
        timings = []
        for pair, row in zip(pairs, run["queries"], strict=True):
            expected = pair.query_zh if language == "zh" else pair.query_en
            if row["error"] is not None or row["query_id"] != pair.id or row["query"] != expected:
                raise ValueError("检索未完整运行。")
            ids = [hit["site_id"] for hit in row["results"]]
            ranks = [hit["rank"] for hit in row["results"]]
            total = row["total_candidates"]
            if (type(total) is not int or not 0 <= total <= len(sites)
                    or len(ids) != min(10, total) or len(set(ids)) != len(ids)
                    or any(type(rank) is not int for rank in ranks)
                    or ranks != list(range(1, len(ids) + 1))
                    or any(type(hit["score"]) not in (float, int)
                           or not math.isfinite(hit["score"]) for hit in row["results"])):
                raise ValueError("候选排名重复或超出范围。")
            elapsed = row["elapsed_ms"]
            if type(elapsed) not in (float, int) or not math.isfinite(elapsed) or elapsed < 0:
                raise ValueError("检索耗时无效。")
            if run["mode"] not in ("bm25", "semantic"):
                trace = row["experiment"]
                expected_translation = (
                    translations[pair.id, language]
                    if _uses_translation(run["mode"], language, v5) else None
                )
                if trace.get("translation") != expected_translation:
                    raise ValueError("跨语言实验追踪与冻结译文不一致。")
                if uses_reranker(run["mode"], v5) and (
                    not trace.get("reranker_id") or config is None
                    or trace["reranker_id"] != config.get("reranker_id")
                ):
                    raise ValueError("重排模型与实验配置不一致。")
                if (trace["method"] != run["mode"] or trace["error"] is not None
                        or trace["retrieval_ms"] != elapsed):
                    raise ValueError("实验追踪与排名不一致。")
                for key in ("elapsed_ms", "api_cost_usd", "retrieval_cost_usd"):
                    value = trace[key]
                    if key != "elapsed_ms" and value is None:
                        continue
                    if type(value) not in (float, int) or not math.isfinite(value) or value < 0:
                        raise ValueError("实验用量或耗时无效。")
            timings.append(elapsed)
            rankings[name][pair.id] = ids
        if run["p95_elapsed_ms"] != _p95(timings):
            raise ValueError("检索报告耗时不匹配。")

    if mismatch := _ablation_mismatch(rankings, runs, config):
        raise ValueError(mismatch)
    pool = build_pool(rankings, [pair.id for pair in pairs])
    if raw["pair_count"] != sum(map(len, pool.values())):
        raise ValueError("候选数量不匹配。")
    for pair, group in zip(pairs, raw["queries"], strict=True):
        if (group["query_id"], group["query_zh"], group["query_en"]) != (
            pair.id, pair.query_zh, pair.query_en,
        ):
            raise ValueError("标注池查询不匹配。")
        candidates = group["candidates"]
        expected_ids = pool[pair.id]
        if (not expected_ids or len(candidates) != len(expected_ids)
                or {item["site_id"] for item in candidates} != expected_ids):
            raise ValueError("候选池与检索报告不一致。")
        for item in candidates:
            site = sites[item["site_id"]]
            if any(item[key] != value for key, value in source_fields(site).items()):
                raise ValueError("候选资料与原文不符。")
            origins = {name for name, by_query in rankings.items() if site.id in by_query[pair.id]}
            if set(item["runs"]) != origins or len(item["runs"]) != len(origins):
                raise ValueError("候选来源与检索报告不一致。")
    return pool, rankings


def rescore_report(
    source: Path, qrels: Path, output: Path, queries: Path | None = None,
) -> dict[str, Any]:
    """Attach judgments to a frozen ranking without loading models or making requests."""
    if output.exists():
        raise ValueError("离线复算须指定新输出文件，不能覆盖已有文件。")
    report = _read_object(source)
    raw = _read_object(source.with_name(f"{source.stem}.pool.json"))
    labels = _read_object(qrels)
    pairs = load_queries() if queries is None else load_queries(queries)
    sites = load_corpus()
    contract = {
        "corpus_sha256": corpus_contract_hash(sites),
        "query_contract_sha256": query_contract_hash(pairs),
    }
    by_id = {site.id: site for site in sites}
    try:
        pool, rankings = verified_pool(report, raw, pairs, by_id, contract)
    except (KeyError, TypeError, AttributeError, OverflowError) as error:
        raise ValueError("评测报告或候选池格式无效。") from error
    metrics, reasons = gated_metrics(
        rankings, qrels_payload=labels, query_ids=list(pool), site_ids=set(by_id),
        corpus_sha256=contract["corpus_sha256"],
        query_contract_sha256=contract["query_contract_sha256"],
    )
    report.update(
        status="evaluated" if metrics is not None else "awaiting_manual_judgments",
        metrics=metrics, metric_gate_reasons=reasons,
        comparison=comparison_rows(metrics, report["runs"]),
        qrels=_label_metadata(qrels, labels),
    )
    write_json(output, report)
    return report


def _evaluate_query(
    experiments: Experiments, mode: EvaluationMethod, query_id: str, query: str,
    dialogue: Dialogue | None, unavailable: str | None, translation: str | None = None,
    *, v5_ablation: bool = False,
) -> dict[str, Any]:
    row: dict[str, Any] = {
        "query_id": query_id, "query": query, "elapsed_ms": None,
        "total_candidates": None, "results": [], "error": None,
    }
    if mode not in ("bm25", "semantic"):
        row["experiment"] = None
    if unavailable:
        row["error"] = unavailable
        return row
    request = SearchRequest(
        query=query, mode="bm25" if mode in ("bm25", "bm25_xlang") else "semantic", limit=10,
    )
    started = perf_counter()
    try:
        trial = experiments.run(
            request, mode, dialogue=dialogue, translation=translation, v5_ablation=v5_ablation,
        )
    except IndexUnavailable as error:
        row["error"] = str(error)
        return row
    elapsed = (perf_counter() - started) * 1000
    if mode not in ("bm25", "semantic"):
        row["experiment"] = trial.trace
        elapsed = trial.trace["retrieval_ms"]
        row["error"] = trial.trace["error"]
    row.update(
        elapsed_ms=elapsed,
        total_candidates=trial.total,
        results=[
            {"rank": rank, "site_id": hit.site.id, "score": hit.score}
            for rank, hit in enumerate(trial.hits, start=1)
        ],
    )
    return row


def evaluate_corpus(
    home: Path, output: Path, qrels: Path | None = None, queries: Path | None = None,
    *, include: Sequence[Method] = (), dialogue: Dialogue | None = None,
    expansions: Path | None = None, zh_rerank_ablation: bool = False,
    v4_ablation: bool = False, v5_ablation: bool = False,
) -> dict[str, Any]:
    """Run the four baselines plus explicitly selected, paired experiments."""
    v4_ablation = v4_ablation or v5_ablation
    zh_rerank_ablation = zh_rerank_ablation or v4_ablation
    conditions = _conditions(
        include, expanded=expansions is not None, zh_rerank_ablation=zh_rerank_ablation,
        v4_ablation=v4_ablation, v5_ablation=v5_ablation,
    )
    methods = [method for method, language in conditions if language == "zh"]
    needs_dialogue = bool(EVAL_DIALOG_METHODS.intersection(methods))
    if needs_dialogue and dialogue is None:
        raise ValueError("所选实验需要配置对话模型。")
    pool_path = output.with_name(f"{output.stem}.pool.json")
    if any(path is not None and path.resolve() in {output.resolve(), pool_path.resolve()}
           for path in (qrels, queries, expansions)):
        raise ValueError("标注或查询输入路径不得与报告或候选池输出路径相同。")
    pairs = load_queries() if queries is None else load_queries(queries)
    query_ids = [pair.id for pair in pairs]
    query_contract_sha256 = query_contract_hash(pairs)
    frozen = _read_object(expansions) if expansions is not None else None
    translations = _translations(frozen, pairs) if frozen is not None else {}
    sites = load_corpus()
    site_ids = {site.id for site in sites}
    corpus_sha256 = corpus_contract_hash(sites)
    qrels_payload = _read_object(qrels) if qrels is not None else None
    if qrels_payload is not None:
        # Reject stale or invalid labels before a paid run. Coverage needs the new pool.
        validate_qrels(
            qrels_payload, corpus_sha256=corpus_sha256,
            query_contract_sha256=query_contract_sha256, query_ids=query_ids,
            site_ids=site_ids, pool={},
        )
    semantic = SemanticIndex(sites, home)
    engine = SearchEngine(sites, semantic)
    experiments = Experiments(engine, home)
    semantic_usable, warmup_error = semantic.status()
    cold_start_ms: float | None = None
    if semantic_usable:
        warmup_started = perf_counter()
        try:
            engine.search(SearchRequest(query=WARMUP_QUERY, mode="semantic", limit=1))
        except IndexUnavailable as error:
            semantic_usable = False
            warmup_error = str(error)
        finally:
            cold_start_ms = (perf_counter() - warmup_started) * 1000
    config: dict[str, Any] = {
        "methods": methods,
        "rrf_k": RRF_K, "rerank_limit": RERANK_LIMIT, "enhance": False,
    }
    if frozen is not None:
        config["expansions"] = frozen
    if zh_rerank_ablation:
        config["zh_rerank_ablation"] = True
    if v4_ablation:
        config["v4_ablation"] = True
    if ROUTED_METHODS.intersection(methods):
        config["v4_routing"] = V4_ROUTING
    if v5_ablation:
        config["v5_ablation"] = True
    if ANSWER_METHODS.intersection(methods):
        config["v5_policy"] = V5_POLICY
    rerank_error = None
    if "rerank" in config["methods"] and semantic_usable:
        started = perf_counter()
        try:
            experiments.run(SearchRequest(query=WARMUP_QUERY, limit=1), "rerank")
        except IndexUnavailable as error:
            rerank_error = str(error)
        config["reranker_id"] = experiments.reranker.model_id
        config["rerank_warmup_ms"] = (perf_counter() - started) * 1000
        config["rerank_warmup_error"] = rerank_error
    if needs_dialogue and dialogue is not None:
        config["dialogue"] = {
            "provider": dialogue.snapshot.provider, "model": dialogue.snapshot.model,
            "local": is_local_model(dialogue.snapshot), "allow_remote": dialogue.allow_remote,
            "usd_per_million": asdict(dialogue.prices) if dialogue.prices else None,
            "max_rounds": MAX_ROUNDS, "max_attempts": RESEARCH_MAX_ATTEMPTS,
            "max_seconds": RESEARCH_MAX_SECONDS,
        }
    rankings: dict[str, dict[str, list[str]]] = {}
    runs: dict[str, Any] = {}
    runs_complete = True
    for mode, language in conditions:
        run_id = f"{mode}_{language}"
        rankings[run_id] = {}
        records = []
        elapsed_values = []
        for pair in pairs:
            query = pair.query_zh if language == "zh" else pair.query_en
            unavailable = rerank_error if uses_reranker(mode, v5_ablation) else None
            if mode not in ("bm25", "bm25_xlang") and not semantic_usable:
                unavailable = warmup_error or "本地语义模型未准备。"
            translation = (
                translations[pair.id, language]
                if _uses_translation(mode, language, v5_ablation) else None
            )
            record = _evaluate_query(
                experiments, mode, pair.id, query, dialogue, unavailable, translation,
                v5_ablation=v5_ablation,
            )
            if record["error"] is not None:
                runs_complete = False
                if mode == "semantic":
                    semantic_usable = False
                    warmup_error = record["error"]
            elif record["elapsed_ms"] is not None:
                elapsed_values.append(record["elapsed_ms"])
            rankings[run_id][pair.id] = [result["site_id"] for result in record["results"]]
            records.append(record)
        runs[run_id] = {
            "mode": mode, "language": language, "queries": records,
            "mean_elapsed_ms": statistics.mean(elapsed_values) if elapsed_values else None,
            "median_elapsed_ms": statistics.median(elapsed_values) if elapsed_values else None,
            "p95_elapsed_ms": _p95(elapsed_values),
            "failed_queries": sum(row["error"] is not None for row in records),
        }
        if mode in EVAL_DIALOG_METHODS:
            runs[run_id]["stop_reasons"] = dict(Counter(
                row["experiment"]["stop_reason"] if row["experiment"] else "unavailable"
                for row in records
            ))
        if mode in ROUTED_METHODS:
            runs[run_id]["route_reasons"] = dict(Counter(
                row["experiment"]["route_reason"] if row["experiment"] else "unavailable"
                for row in records
            ))
    run_sha256 = run_fingerprint(runs, config)
    mismatch = _ablation_mismatch(rankings, runs, config) if runs_complete else None
    if mismatch:
        runs_complete = False
    metrics, reasons = gated_metrics(
        rankings,
        qrels_payload=qrels_payload,
        corpus_sha256=corpus_sha256,
        query_contract_sha256=query_contract_sha256,
        query_ids=query_ids,
        site_ids=site_ids,
        runs_complete=runs_complete,
    )
    if mismatch:
        reasons.append(mismatch)
    pool = build_pool(rankings, query_ids)
    by_id = {site.id: site for site in sites}
    pool_records = [
        {
            "query_id": pair.id,
            "query_zh": pair.query_zh,
            "query_en": pair.query_en,
            "candidates": [
                {
                    **source_fields(by_id[site_id]),
                    "runs": [
                        run_id
                        for run_id, queries in rankings.items()
                        if site_id in queries[pair.id]
                    ],
                }
                for site_id in sorted(pool[pair.id])
            ],
        }
        for pair in pairs
    ]
    pool_signature = hashlib.sha256(
        json.dumps(
            {
                "corpus_sha256": corpus_sha256,
                "query_contract_sha256": query_contract_sha256,
                "pool": {query_id: sorted(site_set) for query_id, site_set in pool.items()},
            },
            sort_keys=True,
            ensure_ascii=False,
        ).encode("utf-8")
    ).hexdigest()
    template_path = output.with_name(f"{output.stem}.qrels-{pool_signature[:12]}.template.json")
    pool_scope = (
        f"同一语料、无过滤、共{len(runs)}组检索结果各取前十条合并去重，"
        "未穷尽全语料相关资料。"
    )
    write_json(
        pool_path,
        {
            "corpus_sha256": corpus_sha256,
            "query_contract_sha256": query_contract_sha256,
            "scope": pool_scope,
            "run_sha256": run_sha256,
            "pair_count": sum(map(len, pool.values())),
            "queries": pool_records,
        },
    )
    template = {
        "confirmed": False,
        "assessor": "",
        "corpus_sha256": corpus_sha256,
        "query_contract_sha256": query_contract_sha256,
        "instructions": (
            "阅读原始资料后填写relevance（0无关/1部分相关/2高度相关）及evidence；完成后确认。"
        ),
        "scope": pool_scope,
        "judgments": [
            {"query_id": pair.id, "site_id": site_id, "relevance": None, "evidence": ""}
            for pair in pairs
            for site_id in sorted(pool[pair.id])
        ],
    }
    template_preserved = template_path.exists()
    if not template_preserved:
        write_json(template_path, template)
    report: dict[str, Any] = {
        "generated_at": datetime.now(UTC).isoformat(),
        "runtime": _runtime_metadata(),
        "experiment_config": config,
        "run_sha256": run_sha256,
        "status": "retrieval_incomplete"
        if not runs_complete
        else ("evaluated" if metrics is not None else "awaiting_manual_judgments"),
        "metrics": metrics,
        "comparison": comparison_rows(metrics, runs),
        "metric_gate_reasons": reasons,
        "runs_complete": runs_complete,
        "corpus_sha256": corpus_sha256,
        "query_contract_sha256": query_contract_sha256,
        "corpus_count": len(sites),
        "model_id": MODEL_ID,
        "model_revision": MODEL_REVISION,
        "text_version": TEXT_VERSION,
        "document_contract": document_contract(sites),
        "lexical_contract": {
            "algorithm": "BM25",
            "tokenizer_version": TOKENIZER_VERSION,
            "normalization": (
                "NFKC, Unicode casefold and Latin diacritic folding to a-z "
                "for canonically decomposable Latin letters"
            ),
            "han": (
                "Whole Han runs plus adjacent two-character fragments within each run; "
                "punctuation and non-Han runs break fragment boundaries. "
                "Single characters match only standalone Han runs."
            ),
            "k1": BM25_K1,
            "b": BM25_B,
        },
        "semantic_ready": semantic_usable,
        "warmup_query": WARMUP_QUERY,
        "cold_start_ms": cold_start_ms,
        "warmup_error": warmup_error,
        "query_pairing": (
            "同一意图的中英文分别检索，基线使用原查询，实验策略由各组方法决定。"
        ),
        "queries": [
            {
                "id": pair.id,
                "query_zh": pair.query_zh,
                "query_en": pair.query_en,
                "topic": pair.topic,
            }
            for pair in pairs
        ],
        "pool_scope": pool_scope,
        "metric_definitions": {
            "recall_at_5": (
                "分母仅为该查询已人工标注相关（等级1或2）的资料数，不是未知全语料召回率。"
            ),
            "ndcg_at_10": (
                "分级收益2**relevance-1，折扣log2(rank+1)；理想排序来自该查询已标注资料。"
            ),
            "no_relevant_queries": "无已标相关资料的查询指标为null，排除于宏平均并单独计数。",
            "latency": (
                "E5 和所选重排模型单独预热，不额外调用对话模型。检索计时包含规划与核验，"
                "不含最终回答生成。p95 使用最近秩法。V5 另计完整问答耗时。"
            ),
            "api_cost_per_query_usd": (
                "仅统计每次检索的平均外部 API 费，不计硬件和电费。"
                "缺少用量或价格时为 null。V5 另计完整问答平均费用。"
            ),
        },
        "qrels": _label_metadata(qrels, qrels_payload),
        "artifacts": {
            "pool": str(pool_path),
            "qrels_template": str(template_path),
            "existing_template_preserved": template_preserved,
        },
        "runs": runs,
    }
    if frozen is not None:
        report["metric_definitions"]["expansions"] = (
            "跨语言组以原查询和冻结译文共同检索。计时和费用均不含离线生成译文。"
        )
    if zh_rerank_ablation:
        report["metric_definitions"]["zh_rerank_ablation"] = (
            "zh_only 仅为中文查询增加英文译文，英文查询保持原样。"
            f"两组重排均以原查询对融合前 {RERANK_LIMIT} 条打分，同分保留融合顺序。"
        )
    if v4_ablation:
        report["metric_definitions"]["v4_ablation"] = (
            "在 Hybrid 与仅中文扩展加重排两条基线上分别运行强制拆解和自适应检索。"
            "单意图直接检索不调用规划模型，其他输入保留实际调用次数与检索用时。"
        )
    if v5_ablation:
        report["metric_definitions"]["v5_ablation"] = (
            "联合约束、单轮核验和多轮核验共享仅中文扩展加重排基线。"
            "单轮和多轮均先检索原问题，检索耗时与费用包括证据核验，不含最终回答生成。"
        )
    write_json(output, report)
    return report
