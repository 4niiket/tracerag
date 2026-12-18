"""Pooled cross-filing retrieval index supporting Dense, BM25, and RRF Hybrid search."""

from __future__ import annotations

import logging
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from typing import Literal, Protocol

import numpy as np
import torch
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

from src.retrieval.chunkers import Chunk

logger = logging.getLogger(__name__)

SearchMode = Literal["dense", "bm25", "hybrid"]
DEFAULT_EMBED_MODEL = "BAAI/bge-base-en-v1.5"
BGE_QUERY_INSTRUCTION = "Represent this sentence for searching relevant passages: "


class EmbedderProtocol(Protocol):
    """Minimal embedding interface for dense retrieval (supports test stubs)."""

    def encode(
        self,
        sentences: list[str],
        *,
        batch_size: int = 32,
        normalize_embeddings: bool = True,
        show_progress_bar: bool = False,
    ) -> np.ndarray: ...


@dataclass(frozen=True)
class ScoredChunk:
    """A retrieved chunk paired with its retrieval or reranking score."""

    chunk: Chunk
    score: float


@dataclass(frozen=True)
class SearchResponse:
    """Pooled retrieval results and isolated query-embedding / search timings."""

    results: list[ScoredChunk]
    t_embed_ms: float
    t_search_ms: float


def tokenize_financial(text: str) -> list[str]:
    """Tokenize text while preserving numbers, decimals, percentages, and tickers."""
    # Remove thousands-separator commas inside numbers (e.g., 1,577.00 -> 1577.00)
    cleaned = re.sub(r"(?<=\d),(?=\d)", "", text)
    return re.findall(r"[a-z0-9]+(?:[._/%-][a-z0-9]+)*%?", cleaned.lower())


def _default_query_instruction(model_name: str) -> str:
    if "bge" in model_name.lower():
        return BGE_QUERY_INSTRUCTION
    return ""


class PooledHybridIndex:
    """Single pooled cross-filing index for Dense, BM25, and RRF Hybrid retrieval."""

    def __init__(
        self,
        chunks: Sequence[Chunk],
        *,
        model_name: str = DEFAULT_EMBED_MODEL,
        embedder: EmbedderProtocol | None = None,
        embeddings: np.ndarray | None = None,
        query_instruction: str | None = None,
        batch_size: int = 128,
        build_dense: bool = True,
        build_bm25: bool = True,
        device: str | None = None,
        show_progress_bar: bool = False,
    ) -> None:
        if not chunks:
            raise ValueError("PooledHybridIndex requires at least one Chunk")

        self.chunks: list[Chunk] = list(chunks)
        self.model_name = model_name
        self.batch_size = batch_size
        self.query_instruction = (
            _default_query_instruction(model_name)
            if query_instruction is None
            else query_instruction
        )

        self._embedder: EmbedderProtocol | None = embedder
        self._device = device
        self._embeddings: np.ndarray | None = None
        self._bm25: BM25Okapi | None = None

        if build_bm25:
            tokenized_corpus = [tokenize_financial(c.text) for c in self.chunks]
            self._bm25 = BM25Okapi(tokenized_corpus)

        if build_dense:
            if embeddings is not None:
                vecs = np.asarray(embeddings, dtype=np.float32)
            else:
                embedder_inst = self._get_embedder()
                texts = [c.text for c in self.chunks]
                vecs = np.asarray(
                    embedder_inst.encode(
                        texts,
                        batch_size=self.batch_size,
                        normalize_embeddings=True,
                        show_progress_bar=show_progress_bar,
                    ),
                    dtype=np.float32,
                )

            if vecs.ndim != 2 or vecs.shape[0] != len(self.chunks):
                raise ValueError(
                    f"Embeddings shape {vecs.shape} does not match {len(self.chunks)} chunks"
                )
            # Ensure L2 normalization for cosine similarity
            norms = np.linalg.norm(vecs, axis=1, keepdims=True)
            norms = np.where(norms == 0.0, 1.0, norms)
            vecs = (vecs / norms).astype(np.float32)

            self._embeddings = vecs

    def _get_embedder(self) -> EmbedderProtocol:
        if self._embedder is None:
            model_kwargs = (
                {"dtype": torch.float16} if self._device in {"mps", "cuda"} else None
            )
            self._embedder = SentenceTransformer(
                self.model_name,
                device=self._device,
                model_kwargs=model_kwargs,
            )
        return self._embedder

    @property
    def embeddings(self) -> np.ndarray | None:
        """Return cached normalized chunk embeddings matrix if dense index is built."""
        return self._embeddings

    def save_embeddings(self, cache_path: Path) -> None:
        """Persist chunk embeddings to a compressed ``.npz`` file."""
        if self._embeddings is None:
            raise RuntimeError("No dense embeddings available to save")
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(cache_path, embeddings=self._embeddings)

    @staticmethod
    def load_embeddings(cache_path: Path) -> np.ndarray:
        """Load chunk embeddings from a ``.npz`` cache file."""
        with np.load(cache_path) as data:
            return np.asarray(data["embeddings"], dtype=np.float32)

    def _embed_query(self, query: str) -> tuple[np.ndarray, float]:
        embedder = self._get_embedder()
        q_text = f"{self.query_instruction}{query}" if self.query_instruction else query
        t0 = perf_counter()
        q_vec = np.asarray(
            embedder.encode(
                [q_text],
                batch_size=1,
                normalize_embeddings=True,
                show_progress_bar=False,
            ),
            dtype=np.float32,
        )
        t_embed_ms = (perf_counter() - t0) * 1000.0
        if q_vec.ndim == 1:
            q_vec = q_vec.reshape(1, -1)
        norm = np.linalg.norm(q_vec, axis=1, keepdims=True)
        norm = np.where(norm == 0.0, 1.0, norm)
        q_vec = (q_vec / norm).astype(np.float32)
        return q_vec, t_embed_ms

    def _dense_top_k(self, q_vec: np.ndarray, k: int) -> list[tuple[int, float]]:
        if self._embeddings is None:
            raise RuntimeError("Dense index was not built")
        limit = min(k, len(self.chunks))
        if limit <= 0:
            return []
        q_flat = q_vec.reshape(-1)
        with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
            scores = self._embeddings @ q_flat
        if limit == len(scores):
            top_indices = np.argsort(-scores, kind="stable")
        else:
            part = np.argpartition(-scores, limit - 1)[:limit]
            top_indices = part[np.argsort(-scores[part], kind="stable")]
        return [(int(idx), float(scores[idx])) for idx in top_indices]

    def _bm25_top_k(self, query: str, k: int) -> list[tuple[int, float]]:
        if self._bm25 is None:
            raise RuntimeError("BM25 index was not built")
        tokens = tokenize_financial(query)
        scores = np.asarray(self._bm25.get_scores(tokens), dtype=np.float64)
        limit = min(k, len(self.chunks))
        if limit <= 0:
            return []
        if limit == len(scores):
            top_indices = np.argsort(-scores, kind="stable")
        else:
            part = np.argpartition(-scores, limit - 1)[:limit]
            top_indices = part[np.argsort(-scores[part], kind="stable")]
        return [(int(idx), float(scores[idx])) for idx in top_indices]

    def search(
        self,
        query: str,
        *,
        mode: SearchMode = "hybrid",
        top_k: int = 30,
        rrf_pool_k: int = 60,
        rrf_k: int = 60,
    ) -> SearchResponse:
        """Execute pooled retrieval in ``dense``, ``bm25``, or ``hybrid`` mode."""
        if top_k <= 0:
            return SearchResponse(results=[], t_embed_ms=0.0, t_search_ms=0.0)

        if mode == "dense":
            q_vec, t_embed_ms = self._embed_query(query)
            t0 = perf_counter()
            ranked = self._dense_top_k(q_vec, top_k)
            t_search_ms = (perf_counter() - t0) * 1000.0
            results = [ScoredChunk(chunk=self.chunks[idx], score=score) for idx, score in ranked]
            return SearchResponse(results=results, t_embed_ms=t_embed_ms, t_search_ms=t_search_ms)

        if mode == "bm25":
            t0 = perf_counter()
            ranked = self._bm25_top_k(query, top_k)
            t_search_ms = (perf_counter() - t0) * 1000.0
            results = [ScoredChunk(chunk=self.chunks[idx], score=score) for idx, score in ranked]
            return SearchResponse(results=results, t_embed_ms=0.0, t_search_ms=t_search_ms)

        if mode == "hybrid":
            q_vec, t_embed_ms = self._embed_query(query)
            t0 = perf_counter()
            dense_hits = self._dense_top_k(q_vec, rrf_pool_k)
            bm25_hits = self._bm25_top_k(query, rrf_pool_k)

            rrf_scores: dict[int, float] = {}
            for rank, (idx, _) in enumerate(dense_hits, start=1):
                rrf_scores[idx] = rrf_scores.get(idx, 0.0) + 1.0 / (rrf_k + rank)
            for rank, (idx, _) in enumerate(bm25_hits, start=1):
                rrf_scores[idx] = rrf_scores.get(idx, 0.0) + 1.0 / (rrf_k + rank)

            fused = sorted(rrf_scores.items(), key=lambda item: (-item[1], item[0]))[:top_k]
            t_search_ms = (perf_counter() - t0) * 1000.0
            results = [ScoredChunk(chunk=self.chunks[idx], score=score) for idx, score in fused]
            return SearchResponse(results=results, t_embed_ms=t_embed_ms, t_search_ms=t_search_ms)

        raise ValueError(f"Unsupported search mode: {mode}")
