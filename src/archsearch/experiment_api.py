"""Opt-in experiments. Shared links cannot authorize transmitting evidence."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from threading import Event
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, model_validator

from archsearch.corpus import CORPUS_VERSION
from archsearch.coverage import CatalogueIndex
from archsearch.experiments import DIALOG_METHODS, Dialogue, Experiments, Method
from archsearch.index import IndexUnavailable
from archsearch.llm import ConfigConflict, ConfigInvalid, LlmManager, LlmUnavailable
from archsearch.search import SearchHit, SearchRequest
from archsearch.subdivisions import SubdivisionUnavailable


class RemoteTarget(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    provider: str
    base_url: str
    model: str


class ExperimentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    search: SearchRequest
    method: Method
    llm_revision: StrictInt | None = Field(default=None, ge=0)
    allow_remote: StrictBool = False
    remote_target: RemoteTarget | None = None

    @model_validator(mode="after")
    def validate_method(self) -> ExperimentRequest:
        uses_llm = self.method in DIALOG_METHODS
        if uses_llm != (self.llm_revision is not None) or (self.allow_remote and not uses_llm):
            raise ValueError("对话模型版本与实验方法不匹配。")
        if self.allow_remote != (self.remote_target is not None):
            raise ValueError("远程模型授权必须绑定本次确认的服务和模型。")
        if self.search.enhance:
            raise ValueError("实验模式不叠加普通检索的查询增强。")
        return self


class ExperimentResponse(BaseModel):
    query: str
    mode: str
    corpus_version: str
    results: list[SearchHit]
    total_candidates: int
    subdivision: str | None
    subdivision_version: str | None
    elapsed_ms: float
    experiment: dict[str, Any]


def experiment_router(
    runner: Experiments, catalogue: CatalogueIndex, manager: LlmManager,
    require_origin: Callable[[Request], None],
) -> APIRouter:
    router = APIRouter(prefix="/api/experiments", dependencies=[Depends(require_origin)])

    @router.post("")
    async def execute(body: ExperimentRequest, request: Request) -> ExperimentResponse:
        search = body.search
        stop = Event()
        try:
            catalogue.validate_filters(
                search.country, search.region, search.type, search.subdivision,
            )
            dialogue = None
            if body.llm_revision is not None:
                snapshot = manager.snapshot(body.llm_revision)
                # Revision counters can repeat after the local service restarts.
                target = body.remote_target
                if target and (
                    target.provider != snapshot.provider or target.base_url != snapshot.base_url
                    or target.model != snapshot.model
                ):
                    raise ConfigConflict("远程服务或模型已更改，请刷新配置后重新确认。")
                dialogue = Dialogue(manager, snapshot, body.allow_remote)
            task = asyncio.create_task(asyncio.to_thread(
                runner.run, search, body.method, dialogue=dialogue, cancelled=stop.is_set,
            ))
            # A cancelled browser fetch must also prevent subsequent, possibly paid calls.
            while not task.done():
                await asyncio.wait([task], timeout=0.25)
                if not task.done() and await request.is_disconnected():
                    stop.set()
                    break
            result = await task
        except ConfigConflict as error:
            raise HTTPException(409, str(error)) from None
        except (LlmUnavailable, ConfigInvalid, IndexUnavailable, SubdivisionUnavailable) as error:
            raise HTTPException(503, str(error)) from None
        except ValueError as error:
            raise HTTPException(422, str(error)) from None
        finally:
            stop.set()
        subdivisions = runner.engine.subdivisions
        return ExperimentResponse(
            query=search.query, mode=search.mode, corpus_version=CORPUS_VERSION,
            results=result.hits, total_candidates=result.total, subdivision=search.subdivision,
            subdivision_version=(
                subdivisions.version if search.subdivision and subdivisions else None
            ),
            elapsed_ms=result.trace["elapsed_ms"], experiment=result.trace,
        )

    return router
