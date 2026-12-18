"""Align FinanceBench evidence passages to exact character offsets in parsed docs."""

from __future__ import annotations

import json
import logging
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from rapidfuzz import fuzz

from src.ingestion.parse_pdfs import PARSED_DOC_DIR, load_financebench_records
from src.schemas import CharSpan

logger = logging.getLogger(__name__)

OFFSET_AUDIT_PATH = Path("artifacts/offset_audit.md")
ALIGNED_SPANS_PATH = Path("artifacts/aligned_spans.json")
SIMILARITY_AUDIT_THRESHOLD = 95.0


@dataclass
class AlignmentResult:
    """Result of aligning a single evidence passage to a parsed document."""

    query_id: str
    doc_id: str
    evidence_idx: int
    span: CharSpan
    similarity: float
    method: str
    evidence_preview: str
    matched_preview: str


def normalize_query_ws(text: str) -> str:
    """Apply NFKC normalization and collapse whitespace runs to single spaces."""
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"\s+", " ", text).strip()


def build_whitespace_index(text: str) -> tuple[str, list[int]]:
    """Collapse whitespace runs in ``text`` while tracking original char indices."""
    norm_chars: list[str] = []
    index_map: list[int] = []
    in_ws = True  # strips leading whitespace

    for idx, ch in enumerate(text):
        if ch.isspace():
            if not in_ws:
                norm_chars.append(" ")
                index_map.append(idx)
                in_ws = True
        else:
            norm_chars.append(ch)
            index_map.append(idx)
            in_ws = False

    if norm_chars and norm_chars[-1] == " ":
        norm_chars.pop()
        index_map.pop()

    return "".join(norm_chars), index_map


def _preview(text: str, limit: int = 240) -> str:
    compact = re.sub(r"\s+", " ", text).strip()
    if len(compact) <= limit:
        return compact
    return compact[: limit - 3] + "..."


def _rapidfuzz_best_span(
    norm_ev: str,
    norm_doc: str,
) -> tuple[int, int, float]:
    """Locate the best matching substring [start, end) in ``norm_doc`` using rapidfuzz."""
    q_len = len(norm_ev)
    doc_len = len(norm_doc)
    if doc_len == 0 or q_len == 0:
        return 0, 0, 0.0

    norm_ev_lower = norm_ev.lower()
    norm_doc_lower = norm_doc.lower()

    if doc_len <= max(q_len * 2, 2500):
        candidate_windows = [(0, doc_len)]
    else:
        # 1. Fast exact-anchor voting to pinpoint candidate regions in O(N) C-speed str.find
        anchor_len = min(32, max(12, q_len // 12))
        num_anchors = 16
        step = max(1, (q_len - anchor_len) // num_anchors)
        anchor_hits: list[int] = []

        if q_len >= anchor_len:
            for offset in range(0, q_len - anchor_len + 1, step):
                anchor = norm_ev_lower[offset : offset + anchor_len]
                start_search = 0
                hits_for_anchor = 0
                while hits_for_anchor < 8:
                    pos = norm_doc_lower.find(anchor, start_search)
                    if pos < 0:
                        break
                    est_start = max(0, pos - offset)
                    anchor_hits.append(est_start)
                    start_search = pos + anchor_len
                    hits_for_anchor += 1

        pad = max(300, q_len // 4)
        win_span = q_len + 2 * pad
        candidate_windows_set: dict[int, tuple[int, int]] = {}

        if anchor_hits:
            bucket_size = max(250, q_len // 3)
            buckets: dict[int, list[int]] = {}
            for est in anchor_hits:
                b = est // bucket_size
                buckets.setdefault(b, []).append(est)
            top_buckets = sorted(buckets.values(), key=len, reverse=True)[:6]
            for hits in top_buckets:
                median_est = sorted(hits)[len(hits) // 2]
                w_start = max(0, median_est - pad)
                w_end = min(doc_len, w_start + win_span)
                candidate_windows_set[w_start] = (w_start, w_end)
            candidate_windows = list(candidate_windows_set.values())
        else:
            # 2. Fallback: fast word-token containment over sliding windows
            ev_words = set(re.findall(r"[a-z0-9]+", norm_ev_lower))
            win_size = min(doc_len, max(q_len * 2, 2500))
            stride = max(win_size // 3, 800)
            scored_windows: list[tuple[int, int, int]] = []
            pos = 0
            while pos < doc_len:
                end = min(pos + win_size, doc_len)
                if ev_words:
                    win_words = set(re.findall(r"[a-z0-9]+", norm_doc_lower[pos:end]))
                    overlap = len(ev_words & win_words)
                else:
                    overlap = 0
                scored_windows.append((overlap, pos, end))
                if end == doc_len:
                    break
                pos += stride
            scored_windows.sort(reverse=True)
            candidate_windows = [(s, e) for _, s, e in scored_windows[:5]]

    best_start = 0
    best_end = min(q_len, doc_len)
    best_score = -1.0

    for w_start, w_end in candidate_windows:
        w_text_lower = norm_doc_lower[w_start:w_end]
        alignment = fuzz.partial_ratio_alignment(norm_ev_lower, w_text_lower)
        if alignment is None:
            continue

        candidates_local = [
            (alignment.dest_start, alignment.dest_end),
            (
                max(0, alignment.dest_start - alignment.src_start),
                min(len(w_text_lower), alignment.dest_end + (q_len - alignment.src_end)),
            ),
        ]
        for local_s, local_e in candidates_local:
            if local_e <= local_s:
                continue
            g_start = w_start + local_s
            g_end = w_start + local_e
            score = float(fuzz.ratio(norm_ev, norm_doc[g_start:g_end]))
            if score > best_score:
                best_score = score
                best_start = g_start
                best_end = g_end

    if best_score < 0.0:
        return 0, min(q_len, doc_len), 0.0
    return best_start, best_end, best_score


def align_evidence_span(
    doc_id: str,
    doc_text: str,
    evidence_text: str,
    *,
    query_id: str = "",
    evidence_idx: int = 0,
    norm_doc: str | None = None,
    index_map: list[int] | None = None,
) -> AlignmentResult:
    """Align an evidence passage to an exact ``CharSpan`` in ``doc_text``."""
    if norm_doc is None or index_map is None:
        norm_doc, index_map = build_whitespace_index(doc_text)

    norm_ev = normalize_query_ws(evidence_text)
    if not norm_ev or not norm_doc:
        return AlignmentResult(
            query_id=query_id,
            doc_id=doc_id,
            evidence_idx=evidence_idx,
            span=CharSpan(doc_id=doc_id, start_char=0, end_char=0),
            similarity=0.0,
            method="empty",
            evidence_preview=_preview(evidence_text),
            matched_preview="",
        )

    # 1. Case-sensitive whitespace-normalized exact match
    exact_pos = norm_doc.find(norm_ev)
    if exact_pos >= 0:
        norm_end = exact_pos + len(norm_ev)
        start_char = index_map[exact_pos]
        end_char = index_map[norm_end - 1] + 1
        return AlignmentResult(
            query_id=query_id,
            doc_id=doc_id,
            evidence_idx=evidence_idx,
            span=CharSpan(doc_id=doc_id, start_char=start_char, end_char=end_char),
            similarity=100.0,
            method="exact_ws",
            evidence_preview=_preview(evidence_text),
            matched_preview=_preview(doc_text[start_char:end_char]),
        )

    # 2. Case-insensitive whitespace-normalized exact match
    ci_pos = norm_doc.lower().find(norm_ev.lower())
    if ci_pos >= 0:
        norm_end = ci_pos + len(norm_ev)
        start_char = index_map[ci_pos]
        end_char = index_map[norm_end - 1] + 1
        sim = float(fuzz.ratio(norm_ev, norm_doc[ci_pos:norm_end]))
        return AlignmentResult(
            query_id=query_id,
            doc_id=doc_id,
            evidence_idx=evidence_idx,
            span=CharSpan(doc_id=doc_id, start_char=start_char, end_char=end_char),
            similarity=sim,
            method="exact_ws_ci",
            evidence_preview=_preview(evidence_text),
            matched_preview=_preview(doc_text[start_char:end_char]),
        )

    # 3. RapidFuzz fallback
    rf_start, rf_end, sim = _rapidfuzz_best_span(norm_ev, norm_doc)
    start_char = index_map[rf_start]
    end_char = index_map[rf_end - 1] + 1
    return AlignmentResult(
        query_id=query_id,
        doc_id=doc_id,
        evidence_idx=evidence_idx,
        span=CharSpan(doc_id=doc_id, start_char=start_char, end_char=end_char),
        similarity=sim,
        method="rapidfuzz",
        evidence_preview=_preview(evidence_text),
        matched_preview=_preview(doc_text[start_char:end_char]),
    )


def write_offset_audit(
    results: list[AlignmentResult],
    audit_path: Path = OFFSET_AUDIT_PATH,
    threshold: float = SIMILARITY_AUDIT_THRESHOLD,
) -> list[AlignmentResult]:
    """Write markdown audit report for any aligned spans with similarity below ``threshold``."""
    flagged = [r for r in results if r.similarity < threshold]
    total = len(results)
    exact_count = sum(1 for r in results if r.method.startswith("exact_ws"))
    fuzzy_count = total - exact_count
    min_sim = min((r.similarity for r in results), default=0.0)
    mean_sim = sum(r.similarity for r in results) / total if total else 0.0

    lines = [
        "# Evidence Offset Alignment Audit",
        "",
        f"- Total evidence passages aligned: **{total}**",
        f"- Whitespace-normalized exact matches: **{exact_count}**",
        f"- RapidFuzz fallback matches: **{fuzzy_count}**",
        f"- Minimum similarity: **{min_sim:.2f}%**",
        f"- Mean similarity: **{mean_sim:.2f}%**",
        f"- Flagged matches (< {threshold:.1f}% similarity): **{len(flagged)}**",
        "",
    ]

    if not flagged:
        lines.append(
            f"All {total} evidence passages aligned with >= {threshold:.1f}% similarity."
        )
    else:
        lines.extend(
            [
                "## Flagged Matches",
                "",
                "| Query ID | Doc ID | Ev # | Method | Similarity | Span |",
                "| --- | --- | ---: | --- | ---: | --- |",
            ]
        )
        for item in flagged:
            span_str = f"[{item.span.start_char}, {item.span.end_char})"
            lines.append(
                f"| `{item.query_id}` | `{item.doc_id}` | {item.evidence_idx} "
                f"| `{item.method}` | {item.similarity:.2f}% | `{span_str}` |"
            )
        lines.append("")
        for item in flagged:
            lines.extend(
                [
                    f"### `{item.query_id}` (`{item.doc_id}`, evidence #{item.evidence_idx}, "
                    f"{item.similarity:.2f}% via `{item.method}`)",
                    f"- **Span**: `[{item.span.start_char}, {item.span.end_char})`",
                    f"- **Evidence**: `{item.evidence_preview}`",
                    f"- **Matched**: `{item.matched_preview}`",
                    "",
                ]
            )

    audit_path.parent.mkdir(parents=True, exist_ok=True)
    audit_path.write_text("\n".join(lines), encoding="utf-8")
    return flagged


def align_financebench_offsets(
    parsed_dir: Path = PARSED_DOC_DIR,
    audit_path: Path = OFFSET_AUDIT_PATH,
    spans_output_path: Path = ALIGNED_SPANS_PATH,
    threshold: float = SIMILARITY_AUDIT_THRESHOLD,
) -> tuple[dict[str, list[CharSpan]], list[AlignmentResult]]:
    """Align all FinanceBench evidence passages to exact character offsets."""
    records = load_financebench_records()
    doc_cache: dict[str, tuple[str, str, list[int]]] = {}
    all_results: list[AlignmentResult] = []
    spans_by_query: dict[str, list[CharSpan]] = {}

    for row in records:
        query_id = row["financebench_id"]
        query_spans: list[CharSpan] = []

        for idx, ev in enumerate(row.get("evidence", [])):
            doc_id = ev["doc_name"]
            if doc_id not in doc_cache:
                doc_path = parsed_dir / f"{doc_id}.txt"
                if not doc_path.exists():
                    raise FileNotFoundError(
                        f"Parsed document missing for {doc_id}: {doc_path}"
                    )
                doc_text = doc_path.read_text(encoding="utf-8")
                norm_doc, index_map = build_whitespace_index(doc_text)
                doc_cache[doc_id] = (doc_text, norm_doc, index_map)

            doc_text, norm_doc, index_map = doc_cache[doc_id]
            res = align_evidence_span(
                doc_id=doc_id,
                doc_text=doc_text,
                evidence_text=ev["evidence_text"],
                query_id=query_id,
                evidence_idx=idx,
                norm_doc=norm_doc,
                index_map=index_map,
            )
            all_results.append(res)
            query_spans.append(res.span)

        spans_by_query[query_id] = query_spans

    write_offset_audit(all_results, audit_path=audit_path, threshold=threshold)

    spans_output_path.parent.mkdir(parents=True, exist_ok=True)
    serialized = {
        qid: [s.model_dump() for s in spans] for qid, spans in spans_by_query.items()
    }
    spans_output_path.write_text(json.dumps(serialized, indent=2), encoding="utf-8")

    return spans_by_query, all_results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    spans_map, results = align_financebench_offsets()
    flagged = [r for r in results if r.similarity < SIMILARITY_AUDIT_THRESHOLD]
    print(
        f"Aligned {len(results)} evidence passages across {len(spans_map)} queries; "
        f"{len(flagged)} flagged (< {SIMILARITY_AUDIT_THRESHOLD}%) in {OFFSET_AUDIT_PATH}"
    )
