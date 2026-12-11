"""Mutually exclusive failure-attribution decision tree for RAG traces."""

from enum import StrEnum

from src.evaluation.metrics import span_recall
from src.schemas import BenchmarkQuery, TraceRecord


class FailureMode(StrEnum):
    """Mutually exclusive outcome categories for a RAG execution trace."""

    PASS = "PASS"
    ABSTENTION_FAILURE = "ABSTENTION_FAILURE"
    GENERATION_CAPABILITY_FAILURE = "GENERATION_CAPABILITY_FAILURE"
    RETRIEVAL_MISS = "RETRIEVAL_MISS"
    RERANKER_CUTOFF_DROP = "RERANKER_CUTOFF_DROP"
    RESIDUAL_GROUNDED_FAILURE = "RESIDUAL_GROUNDED_FAILURE"


def classify_trace(
    query: BenchmarkQuery,
    trace: TraceRecord,
    threshold: float = 0.5,
) -> FailureMode:
    """Assign a single mutually exclusive failure mode (or PASS) to a RAG trace.

    Decision tree order:
    1. If ``not query.is_answerable`` -> ``PASS`` if ``trace.rag_abstained`` else
       ``ABSTENTION_FAILURE``.
    2. If ``trace.rag_correct`` -> ``PASS``.
    3. If ``not trace.oracle_correct`` -> ``GENERATION_CAPABILITY_FAILURE``.
    4. If ``pool_recall < threshold`` -> ``RETRIEVAL_MISS``.
    5. If ``packed_recall < threshold`` -> ``RERANKER_CUTOFF_DROP``.
    6. Otherwise -> ``RESIDUAL_GROUNDED_FAILURE``.
    """
    if not 0.0 <= threshold <= 1.0:
        raise ValueError(f"threshold must be between 0.0 and 1.0, got {threshold}")

    if not query.is_answerable:
        return FailureMode.PASS if trace.rag_abstained else FailureMode.ABSTENTION_FAILURE

    if trace.rag_correct:
        return FailureMode.PASS

    if not trace.oracle_correct:
        return FailureMode.GENERATION_CAPABILITY_FAILURE

    pool_recall = span_recall(query.gold_spans, trace.candidate_pool_spans)
    if pool_recall < threshold:
        return FailureMode.RETRIEVAL_MISS

    packed_recall = span_recall(query.gold_spans, trace.packed_context_spans)
    if packed_recall < threshold:
        return FailureMode.RERANKER_CUTOFF_DROP

    return FailureMode.RESIDUAL_GROUNDED_FAILURE
