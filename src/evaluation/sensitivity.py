"""Threshold sensitivity analysis and RESIDUAL_GROUNDED_FAILURE audit exporter."""

from __future__ import annotations

import argparse
import logging
from collections import Counter, defaultdict
from collections.abc import Sequence
from pathlib import Path

from src.evaluation.classifier import FailureMode, classify_trace
from src.evaluation.oracle import BENCHMARK_PATH, load_benchmark
from src.ingestion.parse_pdfs import PARSED_DOC_DIR
from src.runner import RUNS_DIR, SWEEP_CONFIGS
from src.schemas import BenchmarkQuery, CharSpan, TraceRecord

logger = logging.getLogger(__name__)

SENSITIVITY_PATH = Path("artifacts/threshold_sensitivity.md")
RESIDUAL_AUDIT_PATH = Path("artifacts/residual_audit_sample.md")
DEFAULT_THRESHOLDS = (0.3, 0.5, 0.7)

ORDERED_MODES: tuple[FailureMode, ...] = (
    FailureMode.PASS,
    FailureMode.ABSTENTION_FAILURE,
    FailureMode.GENERATION_CAPABILITY_FAILURE,
    FailureMode.RETRIEVAL_MISS,
    FailureMode.RERANKER_CUTOFF_DROP,
    FailureMode.RESIDUAL_GROUNDED_FAILURE,
)


def _load_runs(runs_dir: Path) -> dict[str, list[TraceRecord]]:
    runs: dict[str, list[TraceRecord]] = {}
    for cfg in SWEEP_CONFIGS:
        run_path = runs_dir / f"{cfg.name}.jsonl"
        if not run_path.exists():
            continue
        traces: list[TraceRecord] = []
        with run_path.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    traces.append(TraceRecord.model_validate_json(line))
        runs[cfg.name] = traces
    return runs


def _extract_spans_text(
    spans: Sequence[CharSpan],
    parsed_dir: Path,
    doc_cache: dict[str, str],
    *,
    snippet_limit: int = 800,
) -> list[str]:
    snippets: list[str] = []
    for idx, sp in enumerate(spans, start=1):
        if sp.doc_id not in doc_cache:
            doc_path = parsed_dir / f"{sp.doc_id}.txt"
            if not doc_path.exists():
                snippets.append(f"[{idx}] `{sp.doc_id}` [{sp.start_char}, {sp.end_char}) (missing)")
                continue
            doc_cache[sp.doc_id] = doc_path.read_text(encoding="utf-8")
        raw = doc_cache[sp.doc_id][sp.start_char : sp.end_char].strip()
        if len(raw) > snippet_limit:
            raw = raw[: snippet_limit - 3] + "..."
        snippets.append(
            f"[{idx}] `{sp.doc_id}` [{sp.start_char}, {sp.end_char}):\n\n```\n{raw}\n```"
        )
    return snippets


def compute_threshold_sensitivity(
    *,
    benchmark_path: Path = BENCHMARK_PATH,
    runs_dir: Path = RUNS_DIR,
    output_path: Path = SENSITIVITY_PATH,
    thresholds: Sequence[float] = DEFAULT_THRESHOLDS,
) -> dict[float, dict[str, Counter[FailureMode]]]:
    """Classify all available sweep runs across ``thresholds`` and write sensitivity Markdown."""
    queries = load_benchmark(benchmark_path)
    query_by_id = {q.query_id: q for q in queries}
    runs = _load_runs(runs_dir)
    if not runs:
        raise FileNotFoundError(f"No run trace files found in {runs_dir}")

    results: dict[float, dict[str, Counter[FailureMode]]] = {}
    aggregate: dict[float, Counter[FailureMode]] = {}

    for thresh in thresholds:
        per_cfg: dict[str, Counter[FailureMode]] = {}
        agg_counter: Counter[FailureMode] = Counter()
        for cfg_name, traces in runs.items():
            counts: Counter[FailureMode] = Counter()
            for tr in traces:
                q = query_by_id.get(tr.query_id)
                if q is None:
                    continue
                mode = classify_trace(q, tr, threshold=thresh)
                counts[mode] += 1
                agg_counter[mode] += 1
            per_cfg[cfg_name] = counts
        results[thresh] = per_cfg
        aggregate[thresh] = agg_counter

    lines = [
        "# Retrieval Recall Threshold Sensitivity Analysis",
        "",
        f"- Configurations evaluated: **{len(runs)}**",
        f"- Thresholds tested: **{', '.join(f'{t:.1f}' for t in thresholds)}**",
        "",
        "## Aggregate Failure-Bucket Distribution Across All Configurations",
        "",
        "| Threshold | Total | " + " | ".join(m.value for m in ORDERED_MODES) + " |",
        "| ---: | ---: | " + " | ".join("---:" for _ in ORDERED_MODES) + " |",
    ]
    for thresh in thresholds:
        cnt = aggregate[thresh]
        total = sum(cnt.values())
        cells = [
            f"{cnt[m]} ({(100.0 * cnt[m] / total) if total else 0.0:.1f}%)"
            for m in ORDERED_MODES
        ]
        lines.append(f"| {thresh:.1f} | {total} | " + " | ".join(cells) + " |")

    lines.extend(["", "## Per-Configuration Breakdown", ""])
    lines.append(
        "| Config | Threshold | " + " | ".join(m.value for m in ORDERED_MODES) + " |"
    )
    lines.append("| --- | ---: | " + " | ".join("---:" for _ in ORDERED_MODES) + " |")

    for cfg_name in runs:
        for thresh in thresholds:
            cnt = results[thresh][cfg_name]
            total = sum(cnt.values())
            cells = [
                f"{cnt[m]} ({(100.0 * cnt[m] / total) if total else 0.0:.1f}%)"
                for m in ORDERED_MODES
            ]
            lines.append(f"| `{cfg_name}` | {thresh:.1f} | " + " | ".join(cells) + " |")

    lines.append("")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return results


def export_residual_audit_sample(
    *,
    benchmark_path: Path = BENCHMARK_PATH,
    runs_dir: Path = RUNS_DIR,
    parsed_dir: Path = PARSED_DOC_DIR,
    output_path: Path = RESIDUAL_AUDIT_PATH,
    threshold: float = 0.5,
    max_samples: int = 25,
) -> list[tuple[str, BenchmarkQuery, TraceRecord]]:
    """Export up to ``max_samples`` RESIDUAL_GROUNDED_FAILURE traces for manual inspection."""
    queries = load_benchmark(benchmark_path)
    query_by_id = {q.query_id: q for q in queries}
    runs = _load_runs(runs_dir)
    if not runs:
        raise FileNotFoundError(f"No run trace files found in {runs_dir}")

    by_cfg: dict[str, list[tuple[str, BenchmarkQuery, TraceRecord]]] = defaultdict(list)
    for cfg_name, traces in runs.items():
        for tr in traces:
            q = query_by_id.get(tr.query_id)
            if q is None:
                continue
            if classify_trace(q, tr, threshold=threshold) == FailureMode.RESIDUAL_GROUNDED_FAILURE:
                by_cfg[cfg_name].append((cfg_name, q, tr))

    # Round-robin across configs to diversify sample while prioritizing distinct query_ids
    selected: list[tuple[str, BenchmarkQuery, TraceRecord]] = []
    seen_qids: set[str] = set()
    cfg_names = sorted(by_cfg.keys())

    # Pass 1: prefer unique query_ids across configs
    idx = 0
    while len(selected) < max_samples:
        progressed = False
        for cfg_name in cfg_names:
            items = by_cfg[cfg_name]
            if idx < len(items):
                progressed = True
                item = items[idx]
                if item[1].query_id not in seen_qids:
                    selected.append(item)
                    seen_qids.add(item[1].query_id)
                    if len(selected) >= max_samples:
                        break
        if not progressed:
            break
        idx += 1

    # Pass 2: if fewer than max_samples unique query_ids exist, fill with remaining residuals
    if len(selected) < max_samples:
        selected_uids = {(c, q.query_id) for c, q, _ in selected}
        for cfg_name in cfg_names:
            for item in by_cfg[cfg_name]:
                if len(selected) >= max_samples:
                    break
                if (item[0], item[1].query_id) not in selected_uids:
                    selected.append(item)
                    selected_uids.add((item[0], item[1].query_id))

    doc_cache: dict[str, str] = {}
    total_residuals = sum(len(v) for v in by_cfg.values())
    lines = [
        "# Residual Grounded Failure Audit Sample",
        "",
        f"- Recall threshold: **{threshold:.1f}**",
        f"- Total `RESIDUAL_GROUNDED_FAILURE` traces observed: **{total_residuals}**",
        f"- Exported sample count: **{len(selected)}**",
        "",
    ]

    if not selected:
        lines.append(
            "No `RESIDUAL_GROUNDED_FAILURE` traces found in the current run artifacts."
        )
    else:
        for i, (cfg_name, q, tr) in enumerate(selected, start=1):
            gold_snips = _extract_spans_text(q.gold_spans, parsed_dir, doc_cache)
            packed_snips = _extract_spans_text(tr.packed_context_spans, parsed_dir, doc_cache)
            lines.extend(
                [
                    f"## {i}. `{cfg_name}` :: `{q.query_id}`",
                    "",
                    f"- **Question**: {q.question}",
                    f"- **Gold Answer**: {q.answer}",
                    f"- **Model Answer**: {tr.model_answer or '(empty)'}",
                    "",
                    "### Gold Evidence Spans",
                    "",
                    *(gold_snips or ["(none)"]),
                    "",
                    "### Packed Context Snippets",
                    "",
                    *(packed_snips or ["(none)"]),
                    "",
                ]
            )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return selected


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run threshold sensitivity analysis and export residual failure audit."
    )
    parser.add_argument(
        "--residual-threshold",
        type=float,
        default=0.5,
        help="Threshold used when sampling RESIDUAL_GROUNDED_FAILURE traces.",
    )
    parser.add_argument(
        "--max-residuals",
        type=int,
        default=25,
        help="Maximum number of residual failure traces to export.",
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    compute_threshold_sensitivity()
    sample = export_residual_audit_sample(
        threshold=args.residual_threshold,
        max_samples=args.max_residuals,
    )
    print(
        f"Saved sensitivity analysis to {SENSITIVITY_PATH} and exported "
        f"{len(sample)} residual traces to {RESIDUAL_AUDIT_PATH}"
    )


if __name__ == "__main__":
    main()
