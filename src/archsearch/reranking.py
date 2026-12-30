"""Lazy CPU scoring with a local, single-output Cross-Encoder."""

from __future__ import annotations

import hashlib
import os
import threading
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from archsearch.index import IndexUnavailable, sha256

if TYPE_CHECKING:
    from sentence_transformers import CrossEncoder
    from sentence_transformers.base.modality_types import PairInput


def _model_id(directory: Path) -> str:
    """Identify the local model without recording user paths or hub metadata."""
    digest = hashlib.sha256()
    for path in sorted(directory.rglob("*")):
        relative = path.relative_to(directory)
        if any(part.startswith(".") for part in relative.parts) or not path.is_file():
            continue
        digest.update(relative.as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(sha256(path).encode("ascii"))
    return f"sha256:{digest.hexdigest()}"


class Reranker:
    def __init__(self, home: Path) -> None:
        self._directory = (home / "reranker").resolve()
        self._model: CrossEncoder | None = None
        self._model_id: str | None = None
        self._lock = threading.Lock()

    @property
    def model_id(self) -> str | None:
        return self._model_id

    def _load(self) -> CrossEncoder:
        if not (self._directory / "config.json").is_file():
            raise IndexUnavailable("本地重排模型缺失，请在数据目录的 reranker 下放置完整模型。")
        os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
        from sentence_transformers import CrossEncoder

        model: CrossEncoder = CrossEncoder(
            str(self._directory), device="cpu", local_files_only=True, trust_remote_code=False,
            max_length=512,
        )
        if model.num_labels != 1:
            raise IndexUnavailable("重排需要输出单个相关性分数的 Cross-Encoder 模型。")
        self._model_id = _model_id(self._directory)
        return model

    def scores(self, query: str, documents: list[str]) -> list[float]:
        if not documents:
            return []
        with self._lock:
            try:
                if self._model is None:
                    self._model = self._load()
                pairs: list[PairInput] = [(query, document) for document in documents]
                values = self._model.predict(
                    pairs, batch_size=8, convert_to_numpy=True, show_progress_bar=False,
                )
                scores = np.asarray(values, dtype=np.float64)
            except IndexUnavailable:
                raise
            except Exception as error:
                raise IndexUnavailable("本地重排失败，请检查 reranker 模型与分词器。") from error
        if scores.shape != (len(documents),) or not np.isfinite(scores).all():
            raise IndexUnavailable("重排模型必须为每条候选资料返回一个有限分数。")
        return [float(score) for score in scores]
