"""Cross-encoder reranker with isolated per-query latency timing."""

from __future__ import annotations

from collections.abc import Sequence
from time import perf_counter
from typing import Protocol

import numpy as np
import torch
from sentence_transformers import CrossEncoder

from src.retrieval.chunkers import Chunk
from src.retrieval.index import ScoredChunk

DEFAULT_RERANKER_MODEL = "BAAI/bge-reranker-base"


class CrossEncoderProtocol(Protocol):
    """Minimal cross-encoder interface for dependency injection in tests."""

    def predict(
        self,
        sentences: list[tuple[str, str]],
        *,
        batch_size: int = 32,
        show_progress_bar: bool = False,
    ) -> np.ndarray | Sequence[float]: ...


class CrossEncoderReranker:
    """Rerank retrieved candidate chunks using a cross-encoder model."""

    def __init__(
        self,
        model_name: str = DEFAULT_RERANKER_MODEL,
        *,
        model: CrossEncoderProtocol | None = None,
        batch_size: int = 32,
        device: str | None = None,
    ) -> None:
        self.model_name = model_name
        self.batch_size = batch_size
        self._device = device
        self._model: CrossEncoderProtocol | None = model

    def _get_model(self) -> CrossEncoderProtocol:
        if self._model is None:
            model_kwargs = (
                {"dtype": torch.float16} if self._device in {"mps", "cuda"} else None
            )
            self._model = CrossEncoder(
                self.model_name,
                device=self._device,
                model_kwargs=model_kwargs,
            )
        return self._model

    def rerank(
        self,
        query: str,
        candidates: Sequence[Chunk | ScoredChunk],
    ) -> tuple[list[ScoredChunk], float]:
        """Score ``(query, chunk.text)`` pairs descending and return ``(results, t_rerank_ms)``."""
        if not candidates:
            return [], 0.0

        chunks = [c.chunk if isinstance(c, ScoredChunk) else c for c in candidates]
        pairs = [(query, chunk.text) for chunk in chunks]
        model = self._get_model()

        t0 = perf_counter()
        raw_scores = model.predict(
            pairs,
            batch_size=self.batch_size,
            show_progress_bar=False,
        )
        t_rerank_ms = (perf_counter() - t0) * 1000.0

        scored = [
            (float(score), idx, chunk)
            for idx, (score, chunk) in enumerate(zip(raw_scores, chunks, strict=True))
        ]
        scored.sort(key=lambda item: (-item[0], item[1]))
        reranked = [ScoredChunk(chunk=chunk, score=score) for score, _, chunk in scored]
        return reranked, t_rerank_ms
