"""Blind review of the default evaluation pool, using the CLI's qrels contract."""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Callable
from dataclasses import asdict
from functools import cache
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from filelock import FileLock, Timeout
from pydantic import BaseModel, ConfigDict, Field

from archsearch.domain import Site
from archsearch.evaluation import (
    RUNS,
    QueryPair,
    Rankings,
    build_pool,
    comparison_rows,
    corpus_contract_hash,
    load_queries,
    query_contract_hash,
    score_rankings,
    validate_qrels,
    write_json,
)


class ReviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    revision: str
    assessor: str


class Judgment(ReviewRequest):
    query_id: str
    site_id: str
    relevance: int | None = Field(ge=0, le=2)
    evidence: str


def _source(site: Site) -> dict[str, str]:
    return {
        "site_id": site.id, "title": site.title, "description": site.description,
        "details": site.details, "source_uri": site.source_uri,
    }


def _verified_pool(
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
    required = {f"{mode}_{language}" for mode, language in RUNS}
    if report["runs_complete"] is not True or set(runs) != required:
        raise HTTPException(409, "检索尚未完整运行，请先准备本地索引并重新评测。")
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
            if (type(total) is not int or len(ids) != min(10, total) or len(set(ids)) != len(ids)
                    or ranks != list(range(1, len(ids) + 1))):
                raise ValueError("候选排名重复或超出范围。")
            elapsed = row["elapsed_ms"]
            if type(elapsed) not in (float, int) or not math.isfinite(elapsed) or elapsed < 0:
                raise ValueError("检索耗时无效。")
            timings.append(elapsed)
            rankings[name][pair.id] = ids
        if run["p95_elapsed_ms"] != sorted(timings)[math.ceil(len(timings) * 0.95) - 1]:
            raise ValueError("检索报告耗时不匹配。")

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
            if any(item[key] != value for key, value in _source(site).items()):
                raise ValueError("候选资料与原文不符。")
            origins = {name for name, by_query in rankings.items() if site.id in by_query[pair.id]}
            if set(item["runs"]) != origins:
                raise ValueError("候选来源与检索报告不一致。")
    return pool, rankings


def judging_router(
    home: Path, corpus: list[Site], require_origin: Callable[[Request], None],
) -> APIRouter:
    router = APIRouter(prefix="/api/judging", dependencies=[Depends(require_origin)])
    folder = home / "reports"
    reviewed = folder / "qrels.reviewed.json"
    sites = {site.id: site for site in corpus}

    @cache
    def corpus_hash() -> str:
        # Hash the app's immutable corpus once, and only when a reviewer opens a pool.
        return corpus_contract_hash(corpus)

    def review(change: ReviewRequest | None) -> dict[str, Any]:
        report = json.loads((folder / "evaluation.json").read_bytes())
        raw = json.loads((folder / "evaluation.pool.json").read_bytes())
        pairs = load_queries()
        contract = {
            "corpus_sha256": corpus_hash(), "query_contract_sha256": query_contract_hash(pairs),
        }
        ranked_pool, rankings = _verified_pool(report, raw, pairs, sites, contract)
        payload = json.loads(reviewed.read_bytes()) if reviewed.exists() else {
            **contract, "confirmed": False, "assessor": "", "judgments": [],
        }
        if (not isinstance(payload, dict) or not isinstance(payload.get("confirmed"), bool)
                or not isinstance(payload.get("assessor"), str)):
            raise ValueError("人工标注格式无效。")

        # Older judgments still affect recall and ideal DCG after a ranking change.
        # Keep them and in-progress notes editable, without reviving blank template rows.
        pool = {key: ids.copy() for key, ids in ranked_pool.items()}
        for row in payload["judgments"]:
            evidence = row.get("evidence", "")
            if not isinstance(evidence, str):
                raise ValueError("标注依据格式无效。")
            if row.get("relevance") is not None or evidence.strip():
                pool[row["query_id"]].add(row["site_id"])

        def validate() -> tuple[dict[str, dict[str, int]], list[str]]:
            return validate_qrels(
                payload, corpus_sha256=contract["corpus_sha256"],
                query_contract_sha256=contract["query_contract_sha256"],
                query_ids=list(pool), site_ids=set(sites), pool=pool,
            )

        judgments, reasons = validate()
        if reasons:
            payload["confirmed"] = False
        records = {(row["query_id"], row["site_id"]): row for row in payload["judgments"]}

        def revision() -> str:
            # A new candidate invalidates a stale tab even if no labels have changed.
            data = json.dumps(
                [payload, {key: sorted(ids) for key, ids in ranked_pool.items()}],
                sort_keys=True, ensure_ascii=False,
            )
            return hashlib.sha256(data.encode()).hexdigest()

        def metadata() -> dict[str, Any]:
            metrics = None
            if payload["confirmed"]:
                metrics = score_rankings(rankings, judgments, list(pool))
            return {
                "revision": revision(), "comparison": comparison_rows(metrics, report["runs"]),
                "assessor": payload["assessor"], "confirmed": payload["confirmed"],
            }

        if change is None:
            queries = []
            for pair in pairs:
                candidates = []
                for site_id in sorted(pool[pair.id]):
                    saved = records.get((pair.id, site_id), {})
                    site = sites[site_id]
                    candidates.append({
                        **_source(site),
                        "excerpts": [
                            {"title": ref.title, "excerpt": ref.excerpt, "uri": ref.uri}
                            for ref in site.source_refs if ref.excerpt.strip()
                        ],
                        "relevance": saved.get("relevance"),
                        "evidence": saved.get("evidence", ""),
                    })
                queries.append({
                    "query_id": pair.id, "query_zh": pair.query_zh, "query_en": pair.query_en,
                    "candidates": candidates,
                })
            return {**metadata(), "queries": queries}

        if change.revision != revision():
            raise HTTPException(409, "标注或候选池已更新，请刷新后再操作。")
        payload["assessor"] = change.assessor.strip()
        if isinstance(change, Judgment):
            if change.site_id not in pool.get(change.query_id, set()):
                raise HTTPException(422, "此资料不在当前问题的候选池内。")
            if change.relevance is not None and not change.evidence.strip():
                raise HTTPException(422, "请填写本次评分的原文依据。")
            # Outside the current rankings, a completely blank draft would vanish on reload.
            if change.site_id not in ranked_pool[change.query_id] and not change.evidence.strip():
                raise HTTPException(422, "请保留这条历史资料的判断依据，以便继续复核。")
            payload["confirmed"] = False
            records[change.query_id, change.site_id] = change.model_dump(
                exclude={"revision", "assessor"},
            )
            payload["judgments"] = list(records.values())
        else:
            payload["confirmed"] = True
            judgments, reasons = validate()
            if reasons:
                raise HTTPException(422, " ".join(reasons))
        result = metadata()
        write_json(reviewed, payload)
        return result

    def transact(change: ReviewRequest | None = None) -> dict[str, Any]:
        try:
            if not folder.is_dir():
                raise FileNotFoundError
            with FileLock(folder / ".judging.lock", timeout=5):
                return review(change)
        except FileNotFoundError:
            raise HTTPException(404, "请先运行 uv run --no-sync archsearch evaluate。") from None
        except Timeout:
            raise HTTPException(409, "标注文件正忙，请稍后重试。") from None
        except (ValueError, TypeError, KeyError, AttributeError, OverflowError):
            raise HTTPException(
                409, "评测报告、候选池或已保存的标注无效或过期，请检查后重试。",
            ) from None
        except OSError:
            raise HTTPException(500, "无法读写本地标注文件，请检查目录权限。") from None

    @router.get("")
    def load() -> dict[str, Any]:
        return transact()

    @router.put("")
    def save(body: Judgment) -> dict[str, Any]:
        return transact(body)

    @router.post("/confirm")
    def confirm(body: ReviewRequest) -> dict[str, Any]:
        return transact(body)

    return router
