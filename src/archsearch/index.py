"""Version-bound local E5 preparation and inference; serving never downloads assets."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import threading
from collections.abc import Callable, Sequence
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, NamedTuple
from zipfile import BadZipFile

import numpy as np
from filelock import FileLock
from numpy.typing import NDArray

from archsearch.config import DEFAULT_HOME, MODEL_ID, MODEL_REVISION, TEXT_VERSION
from archsearch.corpus import build_document
from archsearch.domain import Site

DIMENSIONS = 384
_BATCH_SIZE = 32
QUERY_PREFIX = "query: "
PASSAGE_PREFIX = "passage: "
REQUIRED_MODEL_FILES = (
    "model.safetensors",
    "config.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "special_tokens_map.json",
    "sentencepiece.bpe.model",
    "modules.json",
    "sentence_bert_config.json",
    "1_Pooling/config.json",
)
MODEL_MARKER = "archsearch-model.json"
_RESOURCE_ERRORS = (OSError, ValueError, KeyError, TypeError, IndexError, EOFError, BadZipFile)
_RESOURCES_CHANGING = "本地模型或索引正在更新，请稍后重试。"
_ENCODER_FAILURE = "本地模型加载或编码失败，请重新运行 prepare 修复模型和索引。"
type _FileSignature = tuple[str, int, int, int] | tuple[str]
type _Documents = list[tuple[str, str]]


class _ResourceSignature(NamedTuple):
    model_and_manifest: tuple[_FileSignature, ...]
    vectors: _FileSignature


class _CachedIndex(NamedTuple):
    manifest: dict[str, Any]
    vectors: NDArray[np.float32]


class IndexUnavailable(RuntimeError):
    """Local semantic resources require preparation or repair."""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _embeddings_filename(digest: str) -> str:
    return f"embeddings-{digest}.npy"


def _file_signature(path: Path) -> _FileSignature:
    try:
        stat = path.stat()
        return (str(path), stat.st_mtime_ns, stat.st_size, stat.st_ino)
    except OSError:
        return (str(path),)


def _model_and_manifest_signature(home: Path) -> tuple[_FileSignature, ...]:
    paths = [
        *(home / "model" / filename for filename in REQUIRED_MODEL_FILES),
        home / "model" / MODEL_MARKER,
        home / "index" / "manifest.json",
    ]
    return tuple(_file_signature(path) for path in paths)


def _snapshot(sites: list[Site]) -> _Documents:
    """Keep prefix verification, encoding and publication on the same input."""
    return [(site.id, build_document(site)) for site in sites]


def document_contract(sites: list[Site]) -> dict[str, Any]:
    return _contract(_snapshot(sites))


def _contract(documents: _Documents) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "model_id": MODEL_ID,
        "model_revision": MODEL_REVISION,
        "text_version": TEXT_VERSION,
        "dimensions": DIMENSIONS,
        "query_prefix": QUERY_PREFIX,
        "passage_prefix": PASSAGE_PREFIX,
        "normalized": True,
        "site_ids": [site_id for site_id, _ in documents],
        "documents_sha256": hashlib.sha256(
            json.dumps([text for _, text in documents], ensure_ascii=False).encode("utf-8")
        ).hexdigest(),
    }


def _model_manifest(model_dir: Path) -> dict[str, Any]:
    if any((model_dir / filename).stat().st_size == 0 for filename in REQUIRED_MODEL_FILES):
        raise IndexUnavailable("本地模型包含空文件。")
    return {
        "schema_version": 1,
        "model_id": MODEL_ID,
        "model_revision": MODEL_REVISION,
        "files": {
            filename: {
                "sha256": sha256(model_dir / filename),
                "size": (model_dir / filename).stat().st_size,
            }
            for filename in REQUIRED_MODEL_FILES
        },
    }


def _validate_model(model_dir: Path) -> None:
    meta = json.loads((model_dir / MODEL_MARKER).read_text("utf-8"))
    if not isinstance(meta, dict) or meta != _model_manifest(model_dir):
        raise IndexUnavailable("本地模型文件校验或固定版本检查失败。")


def _validate_vectors(vectors: NDArray[Any], rows: int) -> NDArray[np.float32]:
    if vectors.shape != (rows, DIMENSIONS) or vectors.dtype != np.float32:
        raise IndexUnavailable("向量形状或类型无效。")
    if not np.isfinite(vectors).all() or not np.allclose(
        np.linalg.norm(vectors, axis=1), 1, atol=1e-3
    ):
        raise IndexUnavailable("向量未归一化或包含非有限数值。")
    return np.asarray(vectors, dtype=np.float32)


def _read_index(index_dir: Path) -> tuple[dict[str, Any], Path]:
    meta = json.loads((index_dir / "manifest.json").read_text("utf-8"))
    if not isinstance(meta, dict):
        raise IndexUnavailable("索引清单格式无效。")
    if "embeddings_file" not in meta:
        return meta, index_dir / "embeddings.npy"
    digest = meta.get("embeddings_sha256")
    if (not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None
            or meta["embeddings_file"] != _embeddings_filename(digest)):
        raise IndexUnavailable("向量文件名与索引清单校验值不匹配。")
    return meta, index_dir / _embeddings_filename(digest)


def _load_vectors(
    documents: _Documents, meta: dict[str, Any], path: Path, model_manifest_hash: str,
) -> NDArray[np.float32]:
    for key, value in _contract(documents).items():
        if meta.get(key) != value:
            raise IndexUnavailable("索引与语料、模型或文本构造版本不匹配。")
    if model_manifest_hash != meta["model_manifest_sha256"]:
        raise IndexUnavailable("索引与本地模型文件清单不匹配。")
    if sha256(path) != meta["embeddings_sha256"]:
        raise IndexUnavailable("向量文件校验失败。")
    loaded = np.load(path, allow_pickle=False)
    if not isinstance(loaded, np.ndarray):
        if hasattr(loaded, "close"):
            loaded.close()
        raise IndexUnavailable("向量文件必须是 NumPy 数组。")
    vectors = _validate_vectors(loaded, len(documents))
    vectors.setflags(write=False)
    return vectors


def _verified_prefix(
    documents: _Documents, index_dir: Path, model_manifest_hash: str,
) -> _CachedIndex | None:
    """The v1 manifest proves an ordered prefix only, not arbitrary individual rows."""
    try:
        meta, path = _read_index(index_dir)
        ids = meta["site_ids"]
        if not isinstance(ids, list) or not 0 < len(ids) <= len(documents):
            return None
        signature = _file_signature(path)
        vectors = _load_vectors(documents[:len(ids)], meta, path, model_manifest_hash)
    except (*_RESOURCE_ERRORS, IndexUnavailable):
        return None
    if signature != _file_signature(path):
        raise IndexUnavailable(_RESOURCES_CHANGING)
    return _CachedIndex(meta, vectors)


class LocalEncoder:
    """One CPU encoder whose inference calls are serialized across request threads."""

    def __init__(self, model_dir: Path) -> None:
        os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(
            str(model_dir), device="cpu", local_files_only=True, trust_remote_code=False
        )
        self.model.max_seq_length = 512
        self.lock = threading.Lock()

    def encode(self, texts: list[str]) -> NDArray[np.float32]:
        with self.lock:
            interactive = sys.stderr is not None and sys.stderr.isatty()
            vectors = np.asarray(
                self.model.encode(
                    texts,
                    batch_size=_BATCH_SIZE,
                    normalize_embeddings=True,
                    convert_to_numpy=True,
                    show_progress_bar=interactive and len(texts) > _BATCH_SIZE,
                ),
                dtype=np.float32,
            )
        return _validate_vectors(vectors, len(texts))


def prepare_index(
    sites: list[Site], home: Path = DEFAULT_HOME, *, force: bool = False,
    progress: Callable[[int, int], None] | None = None,
) -> dict[str, Any]:
    """Report reused and total passage counts once, then encode any remaining passages."""
    home = Path(home)
    home.mkdir(parents=True, exist_ok=True)
    with FileLock(home / ".prepare-index.lock"):
        return _prepare_index(sites, home, force=force, progress=progress)


def _prepare_index(
    sites: list[Site], home: Path, *, force: bool, progress: Callable[[int, int], None] | None,
) -> dict[str, Any]:
    model_dir = home / "model"
    index_dir = home / "index"
    model_dir.mkdir(parents=True, exist_ok=True)
    index_dir.mkdir(parents=True, exist_ok=True)
    marker = model_dir / MODEL_MARKER
    initial = _model_and_manifest_signature(home)
    try:
        _validate_model(model_dir)
    except (*_RESOURCE_ERRORS, IndexUnavailable):
        from huggingface_hub import snapshot_download

        force = True
        os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
        snapshot_download(
            repo_id=MODEL_ID,
            revision=MODEL_REVISION,
            local_dir=str(model_dir),
            force_download=marker.exists(),
            allow_patterns=[
                "*.json",
                "model.safetensors",
                "sentencepiece.bpe.model",
                "1_Pooling/*",
                "README.md",
                "LICENSE",
            ],
        )
        model_meta = _model_manifest(model_dir)

        with TemporaryDirectory(dir=model_dir, prefix=".prepare-") as staging:
            marker_temp = Path(staging) / MODEL_MARKER
            marker_temp.write_text(json.dumps(model_meta, sort_keys=True), "utf-8")
            marker_temp.replace(marker)
    model_manifest_hash = sha256(marker)
    documents = _snapshot(sites)
    cached = None if force else _verified_prefix(documents, index_dir, model_manifest_hash)
    if cached is not None and initial != _model_and_manifest_signature(home):
        raise IndexUnavailable(_RESOURCES_CHANGING)
    offset = len(cached.vectors) if cached is not None else 0
    if progress is not None:
        progress(offset, len(documents))
    if cached is not None and offset == len(documents):
        return cached.manifest
    encoder = LocalEncoder(model_dir)
    passages = [PASSAGE_PREFIX + text for _, text in documents[offset:]]
    vectors = _validate_vectors(encoder.encode(passages), len(passages))
    if cached is not None:
        vectors = np.concatenate((cached.vectors, vectors), axis=0)
    _validate_model(model_dir)
    if sha256(marker) != model_manifest_hash:
        raise IndexUnavailable(_RESOURCES_CHANGING)
    with TemporaryDirectory(dir=index_dir, prefix=".prepare-") as staging:
        staged_index = Path(staging)
        next_vectors = staged_index / "embeddings.npy"
        next_manifest = staged_index / "manifest.json"
        np.save(next_vectors, vectors, allow_pickle=False)
        embeddings_hash = sha256(next_vectors)
        filename = _embeddings_filename(embeddings_hash)
        manifest = _contract(documents) | {
            "embeddings_sha256": embeddings_hash,
            "embeddings_file": filename,
            "model_manifest_sha256": model_manifest_hash,
        }
        next_manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), "utf-8")
        published_vectors = index_dir / filename
        if not published_vectors.is_file() or sha256(published_vectors) != embeddings_hash:
            next_vectors.replace(published_vectors)
        # The manifest is the commit point. Readers may still hold the previous vectors open.
        next_manifest.replace(index_dir / "manifest.json")
    return manifest


class SemanticIndex:
    def __init__(self, sites: list[Site], home: Path = DEFAULT_HOME) -> None:
        self.sites = list(sites)
        self.home = Path(home)
        self.vectors: NDArray[np.float32] | None = None
        self.encoder: LocalEncoder | None = None
        self._state_lock = threading.Lock()
        self._inference_lock = threading.Lock()
        self.reason: str | None = None
        self._signature: _ResourceSignature | None = None
        self._vectors_path = self.home / "index" / "embeddings.npy"
        self._refresh()

    def _resource_signature(self, vectors_path: Path | None = None) -> _ResourceSignature:
        return _ResourceSignature(
            _model_and_manifest_signature(self.home),
            _file_signature(vectors_path or self._vectors_path),
        )

    def _refresh(self) -> None:
        # Call under _state_lock after construction.
        initial = self._resource_signature()
        if initial == self._signature:
            return
        signature = initial
        vectors_path = self._vectors_path
        self.encoder = None
        self.vectors = None
        self.reason = None
        try:
            meta, vectors_path = _read_index(self.home / "index")
            signature = self._resource_signature(vectors_path)
            if signature.model_and_manifest == initial.model_and_manifest:
                model_dir = self.home / "model"
                _validate_model(model_dir)
                self.vectors = _load_vectors(
                    _snapshot(self.sites), meta, vectors_path, sha256(model_dir / MODEL_MARKER)
                )
        except (*_RESOURCE_ERRORS, IndexUnavailable) as error:
            self.reason = f"{error} 请运行 uv run archsearch prepare 修复本地模型和索引。"
        self._vectors_path = vectors_path
        self._signature = signature
        if (signature.model_and_manifest != initial.model_and_manifest
                or signature != self._resource_signature()):
            self.vectors = None
            self.reason = _RESOURCES_CHANGING
            self._signature = None

    def status(self) -> tuple[bool, str | None]:
        """Read verified resource readiness without waiting for inference."""
        with self._state_lock:
            self._refresh()
            return self.reason is None and self.vectors is not None, self.reason

    @property
    def ready(self) -> bool:
        return self.status()[0]

    def _matches_snapshot(
        self, signature: _ResourceSignature | None, vectors: NDArray[np.float32],
    ) -> bool:
        return (self.vectors is vectors and self._signature == signature
                and signature == self._resource_signature())

    def _record_encoder_failure(
        self, signature: _ResourceSignature | None, vectors: NDArray[np.float32],
    ) -> str:
        with self._state_lock:
            if not self._matches_snapshot(signature, vectors):
                return _RESOURCES_CHANGING
            self.encoder = None
            self.vectors = None
            self.reason = _ENCODER_FAILURE
            return self.reason

    def scores(self, query: str) -> NDArray[np.float32]:
        return self.scores_many((query,))[0]

    def scores_many(self, queries: Sequence[str]) -> tuple[NDArray[np.float32], ...]:
        """Score one request against a single verified model and vector snapshot."""
        if not queries:
            return ()
        with self._inference_lock:
            with self._state_lock:
                self._refresh()
                vectors, encoder, signature = self.vectors, self.encoder, self._signature
                if self.reason is not None or vectors is None:
                    raise IndexUnavailable(self.reason or "语义索引不可用。")
            if encoder is None:
                try:
                    encoder = LocalEncoder(self.home / "model")
                except Exception as error:
                    reason = self._record_encoder_failure(signature, vectors)
                    raise IndexUnavailable(reason) from error
                with self._state_lock:
                    if not self._matches_snapshot(signature, vectors):
                        raise IndexUnavailable(_RESOURCES_CHANGING)
                    self.encoder = encoder
            try:
                scores = []
                for query in queries:
                    query_vectors = _validate_vectors(encoder.encode([QUERY_PREFIX + query]), 1)
                    scores.append(np.asarray(vectors @ query_vectors[0], dtype=np.float32))
            except Exception as error:
                raise IndexUnavailable(self._record_encoder_failure(signature, vectors)) from error
            with self._state_lock:
                if not self._matches_snapshot(signature, vectors):
                    raise IndexUnavailable(_RESOURCES_CHANGING)
            return tuple(scores)
