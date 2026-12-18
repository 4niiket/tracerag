"""Deterministic paired bootstrap confidence intervals and final metrics tables."""

from __future__ import annotations

import argparse
import json
import logging
from collections import Counter
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

from src.evaluation.classifier import FailureMode, classify_trace
from src.evaluation.metrics import span_mrr, span_recall
from src.evaluation.oracle import BENCHMARK_PATH, ORACLE_OUTPUT_PATH, load_benchmark
from src.runner import RUNS_DIR, SWEEP_CONFIGS
from src.schemas import BenchmarkQuery, TraceRecord

logger = logging.getLogger(__name__)

FINAL_METRICS_PATH = Path("artifacts/final_metrics.json")
FINAL_TABLE_PATH = Path("artifacts/final_results_table.md")
BASELINE_CONFIG_NAME = "fixed_dense_no_rerank"

ORDERED_MODES: tuple[FailureMode, ...] = (
    FailureMode.PASS,
    FailureMode.ABSTENTION_FAILURE,
    FailureMode.GENERATION_CAPABILITY_FAILURE,
    FailureMode.RETRIEVAL_MISS,
    FailureMode.RERANKER_CUTOFF_DROP,
    FailureMode.RESIDUAL_GROUNDED_FAILURE,
)


@dataclass(frozen=True)
class BootstrapInterval:
    """Point estimate and percentile bootstrap confidence interval."""

    point: float
    low: float
    high: float
    n: int


def bootstrap_ci(
    values: Sequence[float],
    *,
    n_resamples: int = 1000,
    seed: int = 42,
    ci: float = 0.95,
) -> BootstrapInterval:
    """Compute a deterministic percentile bootstrap CI for the sample mean."""
    if n_resamples <= 0:
        raise ValueError(f"n_resamples must be positive, got {n_resamples}")
    if not 0.0 < ci < 1.0:
        raise ValueError(f"ci must be in (0, 1), got {ci}")

    arr = np.asarray(values, dtype=np.float64)
    n = len(arr)
    if n == 0:
        raise ValueError("Cannot bootstrap an empty sequence")

    point = float(np.mean(arr))
    if np.all(arr == arr[0]):
        return BootstrapInterval(point=point, low=point, high=point, n=n)

    rng = np.random.default_rng(seed)
    indices = rng.integers(0, n, size=(n_resamples, n))
    means = arr[indices].mean(axis=1)
    alpha = (1.0 - ci) / 2.0
    low, high = np.percentile(means, [100.0 * alpha, 100.0 * (1.0 - alpha)])
    return BootstrapInterval(
        point=point,
        low=min(float(low), point),
        high=max(float(high), point),
        n=n,
    )


def paired_bootstrap_delta_ci(
    target_values: Sequence[float],
    baseline_values: Sequence[float],
    *,
    n_resamples: int = 1000,
    seed: int = 42,
    ci: float = 0.95,
) -> BootstrapInterval:
    """Compute paired bootstrap delta (target - baseline) and its 95% CI."""
    if len(target_values) != len(baseline_values):
        raise ValueError(
            f"Paired lengths must match: {len(target_values)} vs {len(baseline_values)}"
        )
    diffs = np.asarray(target_values, dtype=np.float64) - np.asarray(
        baseline_values, dtype=np.float64
    )
    return bootstrap_ci(diffs, n_resamples=n_resamples, seed=seed, ci=ci)


def _percentile(values: Sequence[float], pct: float) -> float:
    if not values:
        return 0.0
    return float(np.percentile(np.asarray(values, dtype=np.float64), pct))


def _load_oracle_summary(oracle_path: Path = ORACLE_OUTPUT_PATH) -> dict | None:
    if not oracle_path.exists():
        return None
    rows = [
        json.loads(line)
        for line in oracle_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    ans = [r for r in rows if r["is_answerable"]]
    unans = [r for r in rows if not r["is_answerable"]]
    lat = [float(r["t_generate_ms"]) for r in rows]
    return {
        "total": len(rows),
        "answerable_correct": sum(1 for r in ans if r["oracle_correct"]),
        "answerable_total": len(ans),
        "answerable_accuracy": (
            sum(1 for r in ans if r["oracle_correct"]) / len(ans) if ans else 0.0
        ),
        "answerable_false_abstentions": sum(1 for r in ans if r["oracle_abstained"]),
        "unanswerable_abstained": sum(1 for r in unans if r["oracle_abstained"]),
        "unanswerable_total": len(unans),
        "latency_p50_ms": _percentile(lat, 50),
        "latency_p95_ms": _percentile(lat, 95),
    }


def _load_traces_by_qid(run_path: Path) -> dict[str, TraceRecord]:
    mapping: dict[str, TraceRecord] = {}
    with run_path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                tr = TraceRecord.model_validate_json(line)
                mapping[tr.query_id] = tr
    return mapping


def _extract_per_query_vectors(
    queries: list[BenchmarkQuery],
    traces_by_qid: dict[str, TraceRecord],
    *,
    threshold: float = 0.5,
) -> dict:
    overall_acc: list[float] = []
    ans_acc: list[float] = []
    unans_acc: list[float] = []
    packed_recalls: list[float] = []
    packed_mrrs: list[float] = []
    pool_recalls: list[float] = []

    retrieval_ms: list[float] = []
    rerank_ms: list[float] = []
    retrieval_rerank_ms: list[float] = []
    generate_ms: list[float] = []
    failure_counts: Counter[FailureMode] = Counter()

    for q in queries:
        tr = traces_by_qid[q.query_id]
        is_ok = 1.0 if (tr.rag_abstained if not q.is_answerable else tr.rag_correct) else 0.0
        overall_acc.append(is_ok)

        if q.is_answerable:
            ans_acc.append(1.0 if tr.rag_correct else 0.0)
            pool_recalls.append(span_recall(q.gold_spans, tr.candidate_pool_spans))
            packed_recalls.append(span_recall(q.gold_spans, tr.packed_context_spans))
            packed_mrrs.append(span_mrr(q.gold_spans, tr.packed_context_spans, threshold=threshold))
        else:
            unans_acc.append(1.0 if tr.rag_abstained else 0.0)

        ret_lat = tr.t_embed_ms + tr.t_search_ms
        retrieval_ms.append(ret_lat)
        rerank_ms.append(tr.t_rerank_ms)
        retrieval_rerank_ms.append(ret_lat + tr.t_rerank_ms)
        generate_ms.append(tr.t_generate_ms)

        mode = classify_trace(q, tr, threshold=threshold)
        failure_counts[mode] += 1

    return {
        "overall_acc": overall_acc,
        "ans_acc": ans_acc,
        "unans_acc": unans_acc,
        "pool_recalls": pool_recalls,
        "packed_recalls": packed_recalls,
        "packed_mrrs": packed_mrrs,
        "retrieval_ms": retrieval_ms,
        "rerank_ms": rerank_ms,
        "retrieval_rerank_ms": retrieval_rerank_ms,
        "generate_ms": generate_ms,
        "failure_counts": {m.value: failure_counts[m] for m in ORDERED_MODES},
    }


def compute_final_metrics(
    *,
    benchmark_path: Path = BENCHMARK_PATH,
    runs_dir: Path = RUNS_DIR,
    oracle_path: Path = ORACLE_OUTPUT_PATH,
    metrics_output_path: Path = FINAL_METRICS_PATH,
    table_output_path: Path = FINAL_TABLE_PATH,
    baseline_config: str = BASELINE_CONFIG_NAME,
    n_resamples: int = 1000,
    seed: int = 42,
    threshold: float = 0.5,
) -> dict:
    """Compute paired bootstrap CIs, latencies, and failure breakdown across all configs."""
    queries = load_benchmark(benchmark_path)
    config_vectors: dict[str, dict] = {}
    config_meta: dict[str, dict] = {}

    for cfg in SWEEP_CONFIGS:
        run_path = runs_dir / f"{cfg.name}.jsonl"
        if not run_path.exists():
            continue
        traces_by_qid = _load_traces_by_qid(run_path)
        missing = [q.query_id for q in queries if q.query_id not in traces_by_qid]
        if missing:
            raise ValueError(f"{run_path} missing {len(missing)} queries (e.g. {missing[0]})")
        config_vectors[cfg.name] = _extract_per_query_vectors(
            queries, traces_by_qid, threshold=threshold
        )
        config_meta[cfg.name] = {
            "config": cfg.name,
            "chunker": cfg.chunker,
            "mode": cfg.mode,
            "rerank": cfg.rerank,
        }

    if not config_vectors:
        raise FileNotFoundError(f"No run files found in {runs_dir}")
    if baseline_config not in config_vectors:
        baseline_config = next(iter(config_vectors.keys()))

    base_vec = config_vectors[baseline_config]
    configs_out: list[dict] = []

    for cfg_name, vec in config_vectors.items():
        overall_ci = bootstrap_ci(vec["overall_acc"], n_resamples=n_resamples, seed=seed)
        ans_ci = bootstrap_ci(vec["ans_acc"], n_resamples=n_resamples, seed=seed)
        unans_ci = bootstrap_ci(vec["unans_acc"], n_resamples=n_resamples, seed=seed)
        recall_ci = bootstrap_ci(vec["packed_recalls"], n_resamples=n_resamples, seed=seed)
        mrr_ci = bootstrap_ci(vec["packed_mrrs"], n_resamples=n_resamples, seed=seed)
        pool_recall_ci = bootstrap_ci(vec["pool_recalls"], n_resamples=n_resamples, seed=seed)

        delta_overall_ci = paired_bootstrap_delta_ci(
            vec["overall_acc"], base_vec["overall_acc"], n_resamples=n_resamples, seed=seed
        )
        delta_ans_ci = paired_bootstrap_delta_ci(
            vec["ans_acc"], base_vec["ans_acc"], n_resamples=n_resamples, seed=seed
        )

        entry = {
            **config_meta[cfg_name],
            "overall_accuracy": asdict(overall_ci),
            "answerable_accuracy": asdict(ans_ci),
            "abstention_accuracy": asdict(unans_ci),
            "pool_recall": asdict(pool_recall_ci),
            "packed_recall": asdict(recall_ci),
            "packed_mrr": asdict(mrr_ci),
            "delta_overall_accuracy_vs_baseline": asdict(delta_overall_ci),
            "delta_answerable_accuracy_vs_baseline": asdict(delta_ans_ci),
            "latency_ms": {
                "retrieval_p50": _percentile(vec["retrieval_ms"], 50),
                "retrieval_p95": _percentile(vec["retrieval_ms"], 95),
                "rerank_p50": _percentile(vec["rerank_ms"], 50),
                "rerank_p95": _percentile(vec["rerank_ms"], 95),
                "retrieval_rerank_p50": _percentile(vec["retrieval_rerank_ms"], 50),
                "retrieval_rerank_p95": _percentile(vec["retrieval_rerank_ms"], 95),
                "generate_p50": _percentile(vec["generate_ms"], 50),
                "generate_p95": _percentile(vec["generate_ms"], 95),
            },
            "failure_counts": vec["failure_counts"],
        }
        configs_out.append(entry)

    payload = {
        "n_queries": len(queries),
        "n_answerable": sum(1 for q in queries if q.is_answerable),
        "n_unanswerable": sum(1 for q in queries if not q.is_answerable),
        "n_resamples": n_resamples,
        "seed": seed,
        "recall_threshold": threshold,
        "baseline_config": baseline_config,
        "oracle_baseline": _load_oracle_summary(oracle_path),
        "configs": configs_out,
    }

    metrics_output_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    _write_results_markdown(payload, table_output_path)
    return payload


def _fmt_pct_ci(d: dict) -> str:
    return f"{100.0 * d['point']:.1f}% [{100.0 * d['low']:.1f}, {100.0 * d['high']:.1f}]"


def _fmt_float_ci(d: dict) -> str:
    return f"{d['point']:.4f} [{d['low']:.4f}, {d['high']:.4f}]"


def _fmt_delta_ci(d: dict, is_baseline: bool) -> str:
    if is_baseline:
        return "0.0 pp (ref)"
    return (
        f"{100.0 * d['point']:+.1f} pp "
        f"[{100.0 * d['low']:+.1f}, {100.0 * d['high']:+.1f}]"
    )


def _write_results_markdown(payload: dict, output_path: Path) -> None:
    baseline = payload["baseline_config"]
    lines = [
        "# TraceRAG Final Results & Paired Bootstrap Summary",
        "",
        f"- Benchmark: **{payload['n_queries']}** queries "
        f"(**{payload['n_answerable']}** answerable, **{payload['n_unanswerable']}** unanswerable)",
        f"- Bootstrap: **{payload['n_resamples']}** paired resamples (`seed={payload['seed']}`, "
        f"95% percentile CIs), recall cutoff `threshold={payload['recall_threshold']}`",
        f"- Paired delta baseline: `{baseline}`",
        "- Statistical power note: At `n=150`/`n=180`, 95% CIs span ~±6–7 pp; at `n=30` "
        "unanswerable negatives, abstention 95% CIs are inherently wide (a single query shifts "
        "accuracy by 3.3 pp).",
        "",
        "## Accuracy, Span Recall@2048 & MRR (with 95% Bootstrap CIs)",
        "",
        "| Config | Overall Acc (n=180) | Answerable Acc (n=150) | Abstention Acc (n=30) | "
        "Packed Recall@2048 | MRR (Packed) | Δ Answerable Acc vs Baseline |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]

    for c in payload["configs"]:
        is_base = c["config"] == baseline
        lines.append(
            f"| `{c['config']}` "
            f"| {_fmt_pct_ci(c['overall_accuracy'])} "
            f"| {_fmt_pct_ci(c['answerable_accuracy'])} "
            f"| {_fmt_pct_ci(c['abstention_accuracy'])} "
            f"| {_fmt_float_ci(c['packed_recall'])} "
            f"| {_fmt_float_ci(c['packed_mrr'])} "
            f"| {_fmt_delta_ci(c['delta_answerable_accuracy_vs_baseline'], is_base)} |"
        )

    lines.extend(
        [
            "",
            "## Stage Latency Breakdown (ms)",
            "",
            "| Config | Retrieval P50 | Retrieval P95 | Rerank P50 | Rerank P95 | "
            "Retr+Rerank P50 | Retr+Rerank P95 | Generate P50 | Generate P95 |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for c in payload["configs"]:
        lat = c["latency_ms"]
        lines.append(
            f"| `{c['config']}` "
            f"| {lat['retrieval_p50']:.2f} | {lat['retrieval_p95']:.2f} "
            f"| {lat['rerank_p50']:.2f} | {lat['rerank_p95']:.2f} "
            f"| {lat['retrieval_rerank_p50']:.2f} | {lat['retrieval_rerank_p95']:.2f} "
            f"| {lat['generate_p50']:.1f} | {lat['generate_p95']:.1f} |"
        )
    lines.append("")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute paired bootstrap metrics and tables.")
    parser.add_argument("--resamples", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--threshold", type=float, default=0.5)
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    payload = compute_final_metrics(
        n_resamples=args.resamples,
        seed=args.seed,
        threshold=args.threshold,
    )
    print(
        f"Computed bootstrap metrics for {len(payload['configs'])} configs -> "
        f"{FINAL_METRICS_PATH} and {FINAL_TABLE_PATH}"
    )


if __name__ == "__main__":
    main()
