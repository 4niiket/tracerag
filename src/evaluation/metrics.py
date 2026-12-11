"""Span-level retrieval evaluation metrics."""

from collections import defaultdict
from collections.abc import Sequence

from src.schemas import CharSpan


def _merge_intervals(spans: Sequence[CharSpan]) -> dict[str, list[tuple[int, int]]]:
    """Group spans by doc_id and merge overlapping or adjacent [start, end) intervals."""
    grouped: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for span in spans:
        if span.end_char > span.start_char:
            grouped[span.doc_id].append((span.start_char, span.end_char))

    merged: dict[str, list[tuple[int, int]]] = {}
    for doc_id, intervals in grouped.items():
        intervals.sort()
        doc_merged: list[tuple[int, int]] = [intervals[0]]
        for start, end in intervals[1:]:
            prev_start, prev_end = doc_merged[-1]
            if start <= prev_end:
                doc_merged[-1] = (prev_start, max(prev_end, end))
            else:
                doc_merged.append((start, end))
        merged[doc_id] = doc_merged
    return merged


def _intersection_length(
    gold_intervals: list[tuple[int, int]],
    retrieved_intervals: list[tuple[int, int]],
) -> int:
    """Compute total overlapping character count between two sorted disjoint interval lists."""
    covered = 0
    i = 0
    j = 0
    while i < len(gold_intervals) and j < len(retrieved_intervals):
        g_start, g_end = gold_intervals[i]
        r_start, r_end = retrieved_intervals[j]
        overlap_start = max(g_start, r_start)
        overlap_end = min(g_end, r_end)
        if overlap_start < overlap_end:
            covered += overlap_end - overlap_start
        if g_end <= r_end:
            i += 1
        else:
            j += 1
    return covered


def _recall_from_merged(
    merged_gold: dict[str, list[tuple[int, int]]],
    total_gold_chars: int,
    retrieved_spans: Sequence[CharSpan],
) -> float:
    """Compute character-level union recall against pre-merged gold intervals."""
    if total_gold_chars <= 0 or not retrieved_spans:
        return 0.0

    merged_retrieved = _merge_intervals(retrieved_spans)
    covered_chars = 0
    for doc_id, gold_intervals in merged_gold.items():
        retrieved_intervals = merged_retrieved.get(doc_id)
        if retrieved_intervals:
            covered_chars += _intersection_length(gold_intervals, retrieved_intervals)

    return covered_chars / total_gold_chars


def span_recall(
    gold_spans: Sequence[CharSpan],
    retrieved_spans: Sequence[CharSpan],
) -> float:
    """Compute character-level union recall across overlapping and multi-span intervals.

    Merges overlapping/adjacent intervals separately within each document for both
    ``gold_spans`` and ``retrieved_spans`` so overlapping chunks are never double-counted.
    Returns ``0.0`` if ``gold_spans`` covers zero characters.
    """
    merged_gold = _merge_intervals(gold_spans)
    total_gold_chars = sum(
        end - start for intervals in merged_gold.values() for start, end in intervals
    )
    return _recall_from_merged(merged_gold, total_gold_chars, retrieved_spans)


def span_mrr(
    gold_spans: Sequence[CharSpan],
    ranked_spans: Sequence[CharSpan],
    threshold: float = 0.5,
) -> float:
    """Compute reciprocal rank of the first ranked span meeting the recall threshold.

    Evaluates each span in ``ranked_spans`` in rank order (1-indexed) and returns
    ``1.0 / rank`` for the first span whose individual ``span_recall`` against
    ``gold_spans`` is at least ``threshold``, or ``0.0`` if none qualifies.
    """
    if not 0.0 <= threshold <= 1.0:
        raise ValueError(f"threshold must be between 0.0 and 1.0, got {threshold}")

    merged_gold = _merge_intervals(gold_spans)
    total_gold_chars = sum(
        end - start for intervals in merged_gold.values() for start, end in intervals
    )
    if total_gold_chars <= 0 or not ranked_spans:
        return 0.0

    for rank, span in enumerate(ranked_spans, start=1):
        if _recall_from_merged(merged_gold, total_gold_chars, [span]) >= threshold:
            return 1.0 / rank
    return 0.0
