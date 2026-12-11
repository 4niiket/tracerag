"""Unit tests for the mutually exclusive 6-branch failure classifier."""

import pytest
from pydantic import ValidationError
from src.evaluation.classifier import FailureMode, classify_trace
from src.schemas import BenchmarkQuery, CharSpan, TraceRecord


def _answerable_query() -> BenchmarkQuery:
    return BenchmarkQuery(
        query_id="q_ans",
        question="What was FY23 revenue?",
        answer="$100M",
        is_answerable=True,
        gold_spans=[CharSpan(doc_id="10k_2023", start_char=100, end_char=200)],
    )


def _unanswerable_query() -> BenchmarkQuery:
    return BenchmarkQuery(
        query_id="q_unans",
        question="What was FY29 revenue?",
        answer="",
        is_answerable=False,
        gold_spans=[],
    )


class TestClassifyTraceDecisionTree:
    def test_unanswerable_abstained_is_pass(self) -> None:
        query = _unanswerable_query()
        trace = TraceRecord(
            query_id=query.query_id,
            oracle_correct=False,
            rag_correct=False,
            rag_abstained=True,
        )
        assert classify_trace(query, trace) == FailureMode.PASS

    def test_unanswerable_not_abstained_is_abstention_failure(self) -> None:
        query = _unanswerable_query()
        # Even if rag_correct or oracle_correct flags are set, unanswerable routes first
        trace = TraceRecord(
            query_id=query.query_id,
            oracle_correct=True,
            rag_correct=True,
            rag_abstained=False,
        )
        assert classify_trace(query, trace) == FailureMode.ABSTENTION_FAILURE

    def test_answerable_rag_correct_is_pass(self) -> None:
        query = _answerable_query()
        # Even with empty retrieval or oracle_correct=False, rag_correct routes to PASS
        trace = TraceRecord(
            query_id=query.query_id,
            candidate_pool_spans=[],
            packed_context_spans=[],
            oracle_correct=False,
            rag_correct=True,
            rag_abstained=False,
        )
        assert classify_trace(query, trace) == FailureMode.PASS

    def test_oracle_incorrect_is_generation_capability_failure(self) -> None:
        query = _answerable_query()
        # Precedes RETRIEVAL_MISS even when candidate_pool_spans is empty
        trace = TraceRecord(
            query_id=query.query_id,
            candidate_pool_spans=[],
            packed_context_spans=[],
            oracle_correct=False,
            rag_correct=False,
            rag_abstained=False,
        )
        assert classify_trace(query, trace) == FailureMode.GENERATION_CAPABILITY_FAILURE

    def test_pool_recall_below_threshold_is_retrieval_miss(self) -> None:
        query = _answerable_query()
        trace = TraceRecord(
            query_id=query.query_id,
            candidate_pool_spans=[CharSpan(doc_id="10k_2023", start_char=100, end_char=149)],
            packed_context_spans=[CharSpan(doc_id="10k_2023", start_char=100, end_char=149)],
            oracle_correct=True,
            rag_correct=False,
            rag_abstained=False,
        )
        assert classify_trace(query, trace, threshold=0.5) == FailureMode.RETRIEVAL_MISS

    def test_packed_recall_below_threshold_is_reranker_cutoff_drop(self) -> None:
        query = _answerable_query()
        trace = TraceRecord(
            query_id=query.query_id,
            candidate_pool_spans=[CharSpan(doc_id="10k_2023", start_char=100, end_char=160)],
            packed_context_spans=[CharSpan(doc_id="10k_2023", start_char=100, end_char=140)],
            oracle_correct=True,
            rag_correct=False,
            rag_abstained=False,
        )
        assert classify_trace(query, trace, threshold=0.5) == FailureMode.RERANKER_CUTOFF_DROP

    def test_all_grounded_still_wrong_is_residual_grounded_failure(self) -> None:
        query = _answerable_query()
        # Boundary test: exact 0.50 recall meets threshold=0.5
        trace = TraceRecord(
            query_id=query.query_id,
            candidate_pool_spans=[CharSpan(doc_id="10k_2023", start_char=100, end_char=150)],
            packed_context_spans=[CharSpan(doc_id="10k_2023", start_char=100, end_char=150)],
            oracle_correct=True,
            rag_correct=False,
            rag_abstained=False,
            t_embed_ms=12.5,
            t_search_ms=4.1,
            t_rerank_ms=18.2,
            t_generate_ms=320.0,
        )
        assert classify_trace(query, trace, threshold=0.5) == FailureMode.RESIDUAL_GROUNDED_FAILURE

    def test_invalid_threshold_and_negative_latency_validation(self) -> None:
        query = _answerable_query()
        trace = TraceRecord(oracle_correct=True, rag_correct=True)
        with pytest.raises(ValueError):
            classify_trace(query, trace, threshold=-0.1)

        with pytest.raises(ValidationError):
            TraceRecord(oracle_correct=True, rag_correct=False, t_generate_ms=-1.0)
