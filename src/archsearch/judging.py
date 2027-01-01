"""Blind review of the server-selected evaluation pool, using the CLI's qrels contract."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from functools import cache
from pathlib import Path, PureWindowsPath
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from filelock import FileLock, Timeout
from pydantic import BaseModel, ConfigDict, Field

from archsearch.domain import Site, SourceReference
from archsearch.evaluation import (
    comparison_rows,
    corpus_contract_hash,
    load_queries,
    query_contract_hash,
    score_rankings,
    source_fields,
    validate_qrels,
    write_json,
)
from archsearch.evaluation import (
    verified_pool as _verified_pool,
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


def _excerpt(ref: SourceReference) -> dict[str, str]:
    return {"title": ref.title, "excerpt": ref.excerpt, "uri": ref.uri}


def _candidate_fields(site: Site) -> dict[str, Any]:
    # Read from the verified corpus without changing the on-disk ranking pool contract.
    return {
        **source_fields(site),
        "description_zh": site.description_zh,
        "types": site.types,
        "names": site.names,
        "periods": site.periods,
        "countries": site.geography.countries if site.geography else [],
        "regions": site.geography.regions if site.geography else [],
        "period_evidence": [item.model_dump() for item in site.period_evidence],
        "phases": [
            {
                "label": phase.label, "kind": phase.kind, "precision": phase.precision,
                "start_year": phase.start_year, "end_year": phase.end_year,
                "sources": [_excerpt(ref) for ref in phase.sources],
            }
            for phase in site.chronology.phases
        ],
        "excerpts": [_excerpt(ref) for ref in site.source_refs if ref.excerpt.strip()],
    }


def validate_report_name(name: str) -> None:
    if (not re.fullmatch(r"[\w-][\w.-]*\.json", name) or ".." in name
            or PureWindowsPath(name).is_reserved() or name.lower() == "qrels.reviewed.json"
            or name.lower().endswith(".pool.json")):
        raise ValueError("--judging-report 仅接受 reports 下的报告文件名，例如 rerank.json。")


def judging_router(
    home: Path, corpus: list[Site], require_origin: Callable[[Request], None],
    *, report_name: str = "evaluation.json", queries: Path | None = None,
) -> APIRouter:
    validate_report_name(report_name)
    pairs = load_queries() if queries is None else load_queries(queries)
    router = APIRouter(prefix="/api/judging", dependencies=[Depends(require_origin)])
    folder = home / "reports"
    report_path = folder / report_name
    pool_path = folder / f"{report_path.stem}.pool.json"
    reviewed = folder / "qrels.reviewed.json"
    sites = {site.id: site for site in corpus}

    @cache
    def corpus_hash() -> str:
        # Hash the app's immutable corpus once, and only when a reviewer opens a pool.
        return corpus_contract_hash(corpus)

    def review(change: ReviewRequest | None) -> dict[str, Any]:
        report = json.loads(report_path.read_bytes())
        raw = json.loads(pool_path.read_bytes())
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
                    candidates.append({
                        **_candidate_fields(sites[site_id]),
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
            # Reports may be generated or replaced while the application is running.
            if folder.resolve() != home.resolve() / "reports" or any(
                path.is_symlink() or (path.exists() and not path.is_file())
                for path in (report_path, pool_path, reviewed)
            ):
                raise HTTPException(409, "报告、候选池和标注必须是 reports 目录中的普通文件。")
            if not folder.is_dir():
                raise FileNotFoundError
            with FileLock(folder / ".judging.lock", timeout=5):
                return review(change)
        except FileNotFoundError:
            raise HTTPException(
                404, f"缺少 {report_name} 或 {pool_path.name}，请先运行 archsearch evaluate 生成。",
            ) from None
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
