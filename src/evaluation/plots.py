"""Generate publication-grade evaluation figures for TraceRAG."""

from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib-cache")

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from src.evaluation.bootstrap import FINAL_METRICS_PATH, ORDERED_MODES, compute_final_metrics
from src.evaluation.classifier import FailureMode

logger = logging.getLogger(__name__)

FIGURES_DIR = Path("artifacts/figures")
PARETO_FIG_PATH = FIGURES_DIR / "pareto_frontier.png"
BREAKDOWN_FIG_PATH = FIGURES_DIR / "failure_breakdown.png"

_FAILURE_COLORS: dict[str, str] = {
    FailureMode.PASS.value: "#009E73",
    FailureMode.ABSTENTION_FAILURE.value: "#CC79A7",
    FailureMode.GENERATION_CAPABILITY_FAILURE.value: "#56B4E9",
    FailureMode.RETRIEVAL_MISS.value: "#D55E00",
    FailureMode.RERANKER_CUTOFF_DROP.value: "#E69F00",
    FailureMode.RESIDUAL_GROUNDED_FAILURE.value: "#6C757D",
}

_FAILURE_LABELS: dict[str, str] = {
    FailureMode.PASS.value: "PASS",
    FailureMode.ABSTENTION_FAILURE.value: "Abstention Failure",
    FailureMode.GENERATION_CAPABILITY_FAILURE.value: "Generation Capability Failure",
    FailureMode.RETRIEVAL_MISS.value: "Retrieval Miss",
    FailureMode.RERANKER_CUTOFF_DROP.value: "Reranker Cutoff Drop",
    FailureMode.RESIDUAL_GROUNDED_FAILURE.value: "Residual Grounded Failure",
}

_SHORT_CONFIG_NAMES: dict[str, str] = {
    "fixed_dense_no_rerank": "fixed / dense",
    "fixed_dense_rerank": "fixed / dense + rerank",
    "fixed_hybrid_no_rerank": "fixed / hybrid",
    "fixed_hybrid_rerank": "fixed / hybrid + rerank",
    "structure_dense_no_rerank": "structure / dense",
    "structure_dense_rerank": "structure / dense + rerank",
    "structure_hybrid_no_rerank": "structure / hybrid",
    "structure_hybrid_rerank": "structure / hybrid + rerank",
}


def _load_or_compute_metrics(metrics_path: Path = FINAL_METRICS_PATH) -> dict:
    if metrics_path.exists():
        return json.loads(metrics_path.read_text(encoding="utf-8"))
    return compute_final_metrics(metrics_output_path=metrics_path)


def _pareto_indices(xs: list[float], ys: list[float]) -> list[int]:
    """Return indices of Pareto-optimal points (minimize x latency, maximize y accuracy)."""
    order = sorted(range(len(xs)), key=lambda i: (xs[i], -ys[i]))
    frontier: list[int] = []
    best_y = -float("inf")
    for idx in order:
        if ys[idx] > best_y:
            frontier.append(idx)
            best_y = ys[idx]
    return frontier


def plot_pareto_frontier(
    metrics: dict,
    output_path: Path = PARETO_FIG_PATH,
) -> Path:
    """Plot Answerable RAG Accuracy (with 95% CI) vs P50/P95 retrieval+rerank latency."""
    configs = metrics["configs"]
    p50_ms = [c["latency_ms"]["retrieval_rerank_p50"] for c in configs]
    p95_ms = [c["latency_ms"]["retrieval_rerank_p95"] for c in configs]
    acc_pct = [100.0 * c["answerable_accuracy"]["point"] for c in configs]
    err_low = [
        100.0 * (c["answerable_accuracy"]["point"] - c["answerable_accuracy"]["low"])
        for c in configs
    ]
    err_high = [
        100.0 * (c["answerable_accuracy"]["high"] - c["answerable_accuracy"]["point"])
        for c in configs
    ]

    frontier = _pareto_indices(p50_ms, acc_pct)
    frontier_set = set(frontier)

    fig, ax = plt.subplots(figsize=(10.5, 6.2), dpi=300)

    # Custom non-overlapping label offsets in points (dx, dy, ha)
    label_offsets: dict[str, tuple[float, float, str]] = {
        "structure_dense_no_rerank": (10, 12, "left"),
        "fixed_dense_no_rerank": (10, -14, "left"),
        "fixed_hybrid_no_rerank": (10, 10, "left"),
        "structure_hybrid_no_rerank": (10, -14, "left"),
        "structure_dense_rerank": (-10, 12, "right"),
        "fixed_hybrid_rerank": (-10, 4, "right"),
        "fixed_dense_rerank": (10, -16, "left"),
        "structure_hybrid_rerank": (12, 8, "left"),
    }

    for idx, c in enumerate(configs):
        name = c["config"]
        is_struct = c["chunker"] == "structure"
        is_opt = idx in frontier_set
        color = "#0072B2" if is_struct else "#D55E00"
        marker = "o" if not c["rerank"] else "s"

        # Horizontal P50 -> P95 span whisker
        ax.plot(
            [p50_ms[idx], p95_ms[idx]],
            [acc_pct[idx], acc_pct[idx]],
            color=color,
            alpha=0.35,
            linewidth=1.6,
            zorder=2,
        )
        # P95 hollow diamond
        ax.scatter(
            [p95_ms[idx]],
            [acc_pct[idx]],
            marker="D",
            s=36,
            facecolors="white",
            edgecolors=color,
            linewidths=1.2,
            alpha=0.85,
            zorder=3,
        )
        # P50 point with 95% bootstrap CI error bars
        ax.errorbar(
            p50_ms[idx],
            acc_pct[idx],
            yerr=[[err_low[idx]], [err_high[idx]]],
            fmt=marker,
            color=color,
            ecolor=color,
            elinewidth=1.4,
            capsize=4,
            markersize=9.5 if is_opt else 7.5,
            markeredgecolor="black" if is_opt else "white",
            markeredgewidth=1.3 if is_opt else 0.7,
            zorder=4,
        )

        dx, dy, ha = label_offsets.get(name, (8, 6, "left"))
        short = _SHORT_CONFIG_NAMES.get(name, name)
        suffix = " (Pareto-optimal)" if is_opt else ""
        ax.annotate(
            f"{short}{suffix}",
            xy=(p50_ms[idx], acc_pct[idx]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=8.5,
            fontweight="bold" if is_opt else "normal",
            ha=ha,
            color="#111111",
        )

    if len(frontier) > 1:
        fx = [p50_ms[i] for i in frontier]
        fy = [acc_pct[i] for i in frontier]
        ax.plot(fx, fy, linestyle="--", color="#009E73", linewidth=1.6, zorder=1)
    elif len(frontier) == 1:
        i = frontier[0]
        ax.axhline(
            acc_pct[i],
            xmin=0.0,
            xmax=1.0,
            linestyle=":",
            color="#009E73",
            linewidth=1.2,
            alpha=0.7,
        )

    # Legend proxies
    legend_handles = [
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#0072B2", markersize=8,
                   label="Structure-Aware (No Rerank, P50)"),
        plt.Line2D([0], [0], marker="s", color="w", markerfacecolor="#0072B2", markersize=8,
                   label="Structure-Aware (+ Rerank, P50)"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#D55E00", markersize=8,
                   label="Fixed-Token (No Rerank, P50)"),
        plt.Line2D([0], [0], marker="s", color="w", markerfacecolor="#D55E00", markersize=8,
                   label="Fixed-Token (+ Rerank, P50)"),
        plt.Line2D([0], [0], marker="D", color="w", markerfacecolor="white",
                   markeredgecolor="#444444", markersize=6.5, label="P95 Latency Marker"),
    ]
    ax.legend(
        handles=legend_handles,
        loc="lower left",
        frameon=True,
        framealpha=0.92,
        fontsize=8.2,
    )

    ax.set_xscale("log")
    ax.set_xlim(10, 11000)
    ax.set_ylim(6, 29)
    ax.set_xlabel(
        "Retrieval + Reranking Latency (ms, log scale; ●/■ = P50, ◇ = P95)",
        fontsize=10.5,
    )
    ax.set_ylabel("Answerable RAG Accuracy (%) with 95% Bootstrap CI", fontsize=10.5)
    ax.set_title(
        "TraceRAG Latency–Accuracy Pareto Frontier (n=150 Answerable Queries, 2,048-Token Budget)",
        fontsize=12,
        fontweight="bold",
        pad=12,
    )
    ax.grid(True, which="both", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    return output_path


def plot_failure_breakdown(
    metrics: dict,
    output_path: Path = BREAKDOWN_FIG_PATH,
) -> Path:
    """Plot stacked horizontal bar chart of the 6 mutually exclusive outcomes per config."""
    configs = list(reversed(metrics["configs"]))  # top-to-bottom order matching tables
    labels = [_SHORT_CONFIG_NAMES.get(c["config"], c["config"]) for c in configs]
    y = np.arange(len(configs))
    total_n = metrics["n_queries"]

    fig, ax = plt.subplots(figsize=(11.2, 5.8), dpi=300)
    left = np.zeros(len(configs), dtype=np.float64)

    for mode in ORDERED_MODES:
        key = mode.value
        counts = np.array([c["failure_counts"][key] for c in configs], dtype=np.float64)
        pcts = 100.0 * counts / total_n
        bars = ax.barh(
            y,
            pcts,
            left=left,
            height=0.62,
            color=_FAILURE_COLORS[key],
            edgecolor="white",
            linewidth=0.7,
            label=_FAILURE_LABELS[key],
        )
        for bar, cnt, pct in zip(bars, counts, pcts, strict=True):
            if pct >= 6.0:
                ax.text(
                    bar.get_x() + bar.get_width() / 2.0,
                    bar.get_y() + bar.get_height() / 2.0,
                    f"{int(cnt)} ({pct:.0f}%)",
                    ha="center",
                    va="center",
                    fontsize=7.8,
                    color="#111111",
                    fontweight="bold" if key == FailureMode.PASS.value else "normal",
                )
        left += pcts

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.5)
    ax.set_xlim(0, 100)
    ax.set_xlabel(f"Share of Benchmark Queries (%, N={total_n} per Configuration)", fontsize=10.5)
    ax.set_title(
        "Mutually Exclusive 6-Outcome Failure Attribution Across 8 Configurations (threshold=0.5)",
        fontsize=11.5,
        fontweight="bold",
        pad=42,
    )
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.13),
        ncol=3,
        frameon=False,
        fontsize=8.6,
    )
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    return output_path


def generate_all_plots(
    metrics_path: Path = FINAL_METRICS_PATH,
    figures_dir: Path = FIGURES_DIR,
) -> tuple[Path, Path]:
    """Generate both Pareto frontier and failure breakdown PNGs at 300 dpi."""
    metrics = _load_or_compute_metrics(metrics_path)
    p1 = plot_pareto_frontier(metrics, output_path=figures_dir / "pareto_frontier.png")
    p2 = plot_failure_breakdown(metrics, output_path=figures_dir / "failure_breakdown.png")
    return p1, p2


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate TraceRAG Week 4 figures.")
    parser.add_argument("--metrics", type=Path, default=FINAL_METRICS_PATH)
    parser.add_argument("--out-dir", type=Path, default=FIGURES_DIR)
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p1, p2 = generate_all_plots(metrics_path=args.metrics, figures_dir=args.out_dir)
    print(f"Saved figures: {p1} and {p2}")


if __name__ == "__main__":
    main()
