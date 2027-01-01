"""Run the same explicitly selected retrieval method from the workbench and the CLI."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from time import perf_counter
from typing import Any, Literal, get_args

from archsearch.agentic import run_agentic
from archsearch.llm import (
    ConfigInvalid,
    LlmManager,
    LlmSnapshot,
    ResearchBudget,
    is_local_model,
)
from archsearch.reranking import Reranker
from archsearch.search import SearchEngine, SearchHit, SearchRequest

Method = Literal["bm25", "semantic", "hybrid", "rerank", "decompose", "adaptive", "agentic"]
METHODS: tuple[Method, ...] = get_args(Method)
DIALOG_METHODS = frozenset({"decompose", "adaptive", "agentic"})
# Frozen translations are supplied by the evaluator, never by a workbench link.
ExpandedMethod = Literal["bm25_xlang", "semantic_xlang", "hybrid_xlang"]
EXPANDED_METHODS: tuple[ExpandedMethod, ...] = get_args(ExpandedMethod)
ZhOnlyMethod = Literal["hybrid_zh_only", "rerank_zh_only"]
ZH_ONLY_METHODS: tuple[ZhOnlyMethod, ...] = get_args(ZhOnlyMethod)
V4StackMethod = Literal["decompose_v3", "adaptive_v3"]
V4_STACK_METHODS: tuple[V4StackMethod, ...] = get_args(V4StackMethod)
V5StackMethod = Literal["joint_v3", "agentic_single", "agentic"]
V5_STACK_METHODS: tuple[V5StackMethod, ...] = get_args(V5StackMethod)
EVAL_DIALOG_METHODS = DIALOG_METHODS.union(V4_STACK_METHODS, V5_STACK_METHODS)
RERANK_METHODS = frozenset({"rerank", "rerank_zh_only", *V4_STACK_METHODS})
EvaluationMethod = Method | ExpandedMethod | ZhOnlyMethod | V4StackMethod | V5StackMethod


def uses_v3_stack(method: EvaluationMethod, v5_ablation: bool) -> bool:
    """The workbench's agentic method has no dependency on frozen evaluation inputs."""
    return method in V4_STACK_METHODS or (v5_ablation and method in V5_STACK_METHODS)


def uses_reranker(method: EvaluationMethod, v5_ablation: bool) -> bool:
    return method in RERANK_METHODS or uses_v3_stack(method, v5_ablation)


@dataclass(frozen=True)
class TokenPrices:
    """Prices for the selected endpoint and model, USD per million tokens."""

    input_usd: float
    output_usd: float

    def __post_init__(self) -> None:
        if not all(math.isfinite(v) and v >= 0 for v in (self.input_usd, self.output_usd)):
            raise ValueError("输入和输出单价必须是有限的非负数。")

    def charge(self, inputs: int | None, outputs: int | None) -> float | None:
        if inputs is None or outputs is None:
            return None
        return (self.input_usd * inputs + self.output_usd * outputs) / 1_000_000


@dataclass(frozen=True)
class Dialogue:
    manager: LlmManager
    snapshot: LlmSnapshot
    allow_remote: bool = False
    prices: TokenPrices | None = None

    def __post_init__(self) -> None:
        if not is_local_model(self.snapshot) and not self.allow_remote:
            raise ConfigInvalid("请明确允许向当前模型服务发送问题及必要的原文摘录。")

    def cost(self, inputs: int | None, outputs: int | None) -> float | None:
        if is_local_model(self.snapshot):
            return 0.0
        return self.prices.charge(inputs, outputs) if self.prices else None


@dataclass
class Trial:
    hits: list[SearchHit]
    total: int
    trace: dict[str, Any]


class Experiments:
    def __init__(self, engine: SearchEngine, home: Path) -> None:
        self.engine = engine
        self.reranker = Reranker(home)

    def run(
        self, request: SearchRequest, method: EvaluationMethod, *, dialogue: Dialogue | None = None,
        cancelled: Callable[[], bool] | None = None, translation: str | None = None,
        v5_ablation: bool = False,
    ) -> Trial:
        lexical = method in ("bm25", "bm25_xlang")
        if request.enhance or request.mode != ("bm25" if lexical else "semantic"):
            raise ValueError("实验方法与基础检索条件不匹配。")
        if method in ("joint_v3", "agentic_single") and not v5_ablation:
            raise ValueError("该实验方法仅用于 V5 消融。")
        if (method not in ZH_ONLY_METHODS and not uses_v3_stack(method, v5_ablation)
                and (method in EXPANDED_METHODS) != (translation is not None)):
            raise ValueError("仅跨语言实验组必须提供冻结译文。")
        started = perf_counter()
        trace: dict[str, Any] = {
            "method": method, "api_cost_usd": 0.0, "retrieval_cost_usd": 0.0,
            "attempts": 0, "error": None,
        }
        if method == "bm25" or method == "semantic":
            hits, total = self.engine.search(request)
        elif method == "bm25_xlang" or method == "semantic_xlang" or method == "hybrid_xlang":
            assert translation is not None
            hits, total = self.engine.search_expanded(
                request, [request.query, translation], hybrid=method == "hybrid_xlang",
            )
            trace["translation"] = translation
        elif (method == "hybrid" or method == "rerank"
              or method == "hybrid_zh_only" or method == "rerank_zh_only"):
            model = self.reranker if method in RERANK_METHODS else None
            if translation is None:
                hits, total = self.engine.hybrid(request, reranker=model)
            else:
                hits, total = self.engine.search_expanded(
                    request, [request.query, translation], hybrid=True, reranker=model,
                )
                trace["translation"] = translation
            if model:
                trace["reranker_id"] = model.model_id
        else:
            if dialogue is None:
                raise ConfigInvalid("此实验需要配置对话模型。")
            budget = ResearchBudget(cancelled=cancelled)
            strategy = ("decompose" if method == "decompose_v3" else
                        "adaptive" if method == "adaptive_v3" else method)
            model = self.reranker if uses_v3_stack(method, v5_ablation) else None
            result = run_agentic(
                self.engine, request, method=strategy, llm=dialogue.manager,
                snapshot=dialogue.snapshot, budget=budget, allow_remote=dialogue.allow_remote,
                reranker=model, translation=translation,
            )
            hits, total = result.results, result.total_candidates
            if model:
                trace["reranker_id"] = model.model_id
            if translation is not None:
                trace["translation"] = translation
            trace.update(result.model_dump(mode="json", exclude={"results", "total_candidates"}))
            trace.update({
                "model": dialogue.snapshot.model,
                "provider": dialogue.snapshot.provider,
                "local": is_local_model(dialogue.snapshot),
                "attempts": budget.attempts,
                "calls": [
                    {**asdict(call), "api_cost_usd": dialogue.cost(
                        call.input_tokens, call.output_tokens,
                    )}
                    for call in budget.calls
                ],
                "input_tokens": budget.input_tokens,
                "output_tokens": budget.output_tokens,
                "api_cost_usd": dialogue.cost(
                    budget.input_tokens, budget.output_tokens,
                ) if budget.attempts else 0.0,
                "retrieval_cost_usd": dialogue.cost(
                    result.retrieval_input_tokens, result.retrieval_output_tokens,
                ) if result.retrieval_attempts else 0.0,
            })
        trace["elapsed_ms"] = (perf_counter() - started) * 1000
        trace.setdefault("retrieval_ms", trace["elapsed_ms"])
        return Trial(hits, total, trace)
