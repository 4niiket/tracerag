"""Unit tests for PooledHybridIndex and CrossEncoderReranker."""

import numpy as np
import pytest
from src.retrieval.chunkers import Chunk
from src.retrieval.index import PooledHybridIndex, tokenize_financial
from src.retrieval.reranker import CrossEncoderReranker


class StubEmbedder:
    """Deterministic bag-of-keyword dense embedder for offline unit tests."""

    def encode(
        self,
        sentences: list[str],
        *,
        batch_size: int = 32,
        normalize_embeddings: bool = True,
        show_progress_bar: bool = False,
    ) -> np.ndarray:
        vocab = ["revenue", "capex", "debt", "margin", "cash", "apple", "boeing", "3m"]
        vecs = []
        for s in sentences:
            low = s.lower()
            v = np.array([1.0 if term in low else 0.05 for term in vocab], dtype=np.float32)
            if normalize_embeddings:
                v = v / np.linalg.norm(v)
            vecs.append(v)
        return np.vstack(vecs)


class StubCrossEncoder:
    """Deterministic cross-encoder stub scoring chunks by keyword hits."""

    def predict(
        self,
        sentences: list[tuple[str, str]],
        *,
        batch_size: int = 32,
        show_progress_bar: bool = False,
    ) -> list[float]:
        scores = []
        for query, passage in sentences:
            q_terms = set(tokenize_financial(query))
            p_terms = set(tokenize_financial(passage))
            scores.append(float(len(q_terms & p_terms)))
        return scores


def _sample_chunks() -> list[Chunk]:
    return [
        Chunk(
            chunk_id="3M_2018_10K::0",
            doc_id="3M_2018_10K",
            start_char=0,
            end_char=56,
            text="3M FY2018 capital expenditure (CapEx) was $1,577 million.",
            token_count=15,
        ),
        Chunk(
            chunk_id="BOEING_2022_10K::0",
            doc_id="BOEING_2022_10K",
            start_char=0,
            end_char=54,
            text="Boeing FY2022 operating margin improved by 12.5% YoY.",
            token_count=14,
        ),
        Chunk(
            chunk_id="COSTCO_2021_10K::0",
            doc_id="COSTCO_2021_10K",
            start_char=0,
            end_char=49,
            text="Costco FY2021 revenue reached $192.05 billion.",
            token_count=12,
        ),
        Chunk(
            chunk_id="BOEING_2022_10K::1",
            doc_id="BOEING_2022_10K",
            start_char=60,
            end_char=118,
            text="Boeing capital expenditure and cash flow in FY2022 grew.",
            token_count=13,
        ),
    ]


class TestFinancialTokenization:
    def test_preserves_numbers_decimals_percentages_and_tickers(self) -> None:
        tokens = tokenize_financial("3M CapEx was $1,577.00 (+12.5%) vs BRK.B in FY2018 10-K")
        assert "3m" in tokens
        assert "1577.00" in tokens
        assert "12.5%" in tokens
        assert "brk.b" in tokens
        assert "10-k" in tokens


class TestPooledHybridIndex:
    def test_cross_document_pooled_search_and_deterministic_rrf(self) -> None:
        chunks = _sample_chunks()
        index = PooledHybridIndex(chunks, embedder=StubEmbedder(), query_instruction="")

        # Query matches chunks across multiple documents in the same pooled space
        resp1 = index.search("3M CapEx $1,577 million", mode="hybrid", top_k=4)
        resp2 = index.search("3M CapEx $1,577 million", mode="hybrid", top_k=4)

        assert [r.chunk.chunk_id for r in resp1.results] == [
            r.chunk.chunk_id for r in resp2.results
        ]
        returned_docs = {r.chunk.doc_id for r in resp1.results}
        assert len(returned_docs) > 1
        assert resp1.results[0].chunk.chunk_id == "3M_2018_10K::0"
        assert resp1.t_embed_ms >= 0.0
        assert resp1.t_search_ms >= 0.0

    def test_dense_and_bm25_modes(self) -> None:
        chunks = _sample_chunks()
        index = PooledHybridIndex(chunks, embedder=StubEmbedder(), query_instruction="")

        bm25_resp = index.search("12.5% margin Boeing", mode="bm25", top_k=2)
        assert bm25_resp.t_embed_ms == 0.0
        assert bm25_resp.results[0].chunk.chunk_id == "BOEING_2022_10K::0"

        dense_resp = index.search("Costco revenue", mode="dense", top_k=2)
        assert dense_resp.t_embed_ms >= 0.0
        assert len(dense_resp.results) == 2

    def test_invalid_mode_raises(self) -> None:
        index = PooledHybridIndex(_sample_chunks(), embedder=StubEmbedder(), query_instruction="")
        with pytest.raises(ValueError, match="Unsupported search mode"):
            index.search("test", mode="invalid")  # type: ignore[arg-type]


class TestCrossEncoderReranker:
    def test_rerank_sorts_descending_and_times(self) -> None:
        chunks = _sample_chunks()
        reranker = CrossEncoderReranker(model=StubCrossEncoder())
        reranked, t_rerank_ms = reranker.rerank("Boeing FY2022 margin 12.5%", chunks)
        assert t_rerank_ms >= 0.0
        assert reranked[0].chunk.chunk_id == "BOEING_2022_10K::0"
        assert reranked[0].score >= reranked[-1].score
