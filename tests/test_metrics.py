"""Unit tests for span-level evaluation metrics and CharSpan schema."""

import pytest
from pydantic import ValidationError
from src.evaluation.metrics import span_mrr, span_recall
from src.schemas import CharSpan


class TestCharSpanValidation:
    def test_valid_span_and_length(self) -> None:
        span = CharSpan(doc_id="doc1", start_char=10, end_char=25)
        assert span.length == 15

    def test_negative_start_raises(self) -> None:
        with pytest.raises(ValidationError):
            CharSpan(doc_id="doc1", start_char=-1, end_char=10)

    def test_inverted_bounds_raises(self) -> None:
        with pytest.raises(ValidationError):
            CharSpan(doc_id="doc1", start_char=20, end_char=10)


class TestSpanRecall:
    def test_exact_match(self) -> None:
        gold = [CharSpan(doc_id="doc1", start_char=0, end_char=100)]
        retrieved = [CharSpan(doc_id="doc1", start_char=0, end_char=100)]
        assert span_recall(gold, retrieved) == pytest.approx(1.0)

    def test_partial_overlap(self) -> None:
        gold = [CharSpan(doc_id="doc1", start_char=0, end_char=100)]
        retrieved = [CharSpan(doc_id="doc1", start_char=25, end_char=75)]
        assert span_recall(gold, retrieved) == pytest.approx(0.5)

    def test_disjoint_and_empty_cases(self) -> None:
        gold = [CharSpan(doc_id="doc1", start_char=0, end_char=50)]
        disjoint = [CharSpan(doc_id="doc1", start_char=50, end_char=100)]
        assert span_recall(gold, disjoint) == 0.0
        assert span_recall(gold, []) == 0.0
        assert span_recall([], disjoint) == 0.0
        assert span_recall([CharSpan(doc_id="doc1", start_char=5, end_char=5)], gold) == 0.0

    def test_overlapping_retrieved_chunks_do_not_double_count(self) -> None:
        gold = [CharSpan(doc_id="doc1", start_char=0, end_char=100)]
        retrieved = [
            CharSpan(doc_id="doc1", start_char=0, end_char=60),
            CharSpan(doc_id="doc1", start_char=40, end_char=100),
            CharSpan(doc_id="doc1", start_char=20, end_char=80),
        ]
        assert span_recall(gold, retrieved) == pytest.approx(1.0)

    def test_overlapping_gold_spans_merged_properly(self) -> None:
        gold = [
            CharSpan(doc_id="doc1", start_char=0, end_char=60),
            CharSpan(doc_id="doc1", start_char=40, end_char=100),
        ]
        retrieved = [CharSpan(doc_id="doc1", start_char=0, end_char=50)]
        assert span_recall(gold, retrieved) == pytest.approx(0.5)

    def test_multi_span_same_document(self) -> None:
        gold = [
            CharSpan(doc_id="doc1", start_char=0, end_char=40),
            CharSpan(doc_id="doc1", start_char=100, end_char=160),
        ]
        retrieved = [
            CharSpan(doc_id="doc1", start_char=20, end_char=120),
        ]
        # Covered: [20, 40) = 20 and [100, 120) = 20 -> 40 / 100 = 0.4
        assert span_recall(gold, retrieved) == pytest.approx(0.4)

    def test_multi_document_isolation(self) -> None:
        gold = [
            CharSpan(doc_id="doc1", start_char=0, end_char=50),
            CharSpan(doc_id="doc2", start_char=0, end_char=50),
        ]
        retrieved = [
            CharSpan(doc_id="doc1", start_char=0, end_char=50),
            CharSpan(doc_id="doc3", start_char=0, end_char=50),
        ]
        assert span_recall(gold, retrieved) == pytest.approx(0.5)


class TestSpanMRR:
    def test_first_rank_hit(self) -> None:
        gold = [CharSpan(doc_id="doc1", start_char=0, end_char=100)]
        ranked = [
            CharSpan(doc_id="doc1", start_char=0, end_char=60),
            CharSpan(doc_id="doc1", start_char=0, end_char=100),
        ]
        assert span_mrr(gold, ranked, threshold=0.5) == pytest.approx(1.0)

    def test_later_rank_hit(self) -> None:
        gold = [CharSpan(doc_id="doc1", start_char=0, end_char=100)]
        ranked = [
            CharSpan(doc_id="doc1", start_char=200, end_char=300),
            CharSpan(doc_id="doc1", start_char=0, end_char=49),
            CharSpan(doc_id="doc1", start_char=50, end_char=100),
        ]
        # Rank 2 has 0.49 < 0.5; Rank 3 has 0.50 >= 0.5
        assert span_mrr(gold, ranked, threshold=0.5) == pytest.approx(1.0 / 3.0)

    def test_no_hit_returns_zero(self) -> None:
        gold = [CharSpan(doc_id="doc1", start_char=0, end_char=100)]
        ranked = [
            CharSpan(doc_id="doc1", start_char=0, end_char=40),
            CharSpan(doc_id="doc1", start_char=40, end_char=80),
        ]
        assert span_mrr(gold, ranked, threshold=0.5) == 0.0

    def test_multi_span_and_custom_threshold(self) -> None:
        gold = [
            CharSpan(doc_id="doc1", start_char=0, end_char=50),
            CharSpan(doc_id="doc2", start_char=0, end_char=50),
        ]
        ranked = [
            CharSpan(doc_id="doc1", start_char=0, end_char=50),
            CharSpan(doc_id="doc2", start_char=0, end_char=50),
        ]
        assert span_mrr(gold, ranked, threshold=0.5) == pytest.approx(1.0)
        assert span_mrr(gold, ranked, threshold=0.6) == 0.0

    def test_empty_and_invalid_threshold(self) -> None:
        gold = [CharSpan(doc_id="doc1", start_char=0, end_char=10)]
        assert span_mrr([], gold) == 0.0
        assert span_mrr(gold, []) == 0.0
        with pytest.raises(ValueError):
            span_mrr(gold, gold, threshold=1.5)
