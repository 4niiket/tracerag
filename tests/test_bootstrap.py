"""Unit tests for deterministic paired bootstrap CIs and final metrics aggregation."""

import json
from pathlib import Path

import pytest
from src.evaluation.bootstrap import (
    bootstrap_ci,
    compute_final_metrics,
    paired_bootstrap_delta_ci,
)
from src.evaluation.plots import generate_all_plots
from src.schemas import BenchmarkQuery, CharSpan, TraceRecord


class TestBootstrapPrimitives:
    def test_deterministic_reproducibility_with_seed_42(self) -> None:
        vals = [1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0, 0, 1]
        ci1 = bootstrap_ci(vals, n_resamples=1000, seed=42)
        ci2 = bootstrap_ci(vals, n_resamples=1000, seed=42)
        assert ci1 == ci2
        assert ci1.low <= ci1.point <= ci1.high

    def test_ci_ordering_and_constant_array_edges(self) -> None:
        all_ones = [1.0] * 20
        ci_ones = bootstrap_ci(all_ones, n_resamples=1000, seed=42)
        assert ci_ones.point == 1.0
        assert ci_ones.low == 1.0
        assert ci_ones.high == 1.0

        skewed = [1.0] * 3 + [0.0] * 27
        ci_skew = bootstrap_ci(skewed, n_resamples=1000, seed=42)
        assert ci_skew.point == pytest.approx(0.1)
        assert 0.0 <= ci_skew.low <= ci_skew.point <= ci_skew.high <= 1.0

    def test_paired_bootstrap_delta_ci_on_binary_arrays(self) -> None:
        base = [1, 0, 1, 0, 0, 1, 0, 0, 1, 0] * 5
        # Strictly improves 5 missed items with 0 regressions
        target = list(base)
        flipped = 0
        for idx, val in enumerate(target):
            if val == 0 and flipped < 5:
                target[idx] = 1
                flipped += 1

        delta = paired_bootstrap_delta_ci(target, base, n_resamples=1000, seed=42)
        assert delta.point == pytest.approx(5 / len(base))
        assert delta.low > 0.0
        assert delta.low <= delta.point <= delta.high

        # Identical arrays give exact zero delta and zero-width CI
        zero_delta = paired_bootstrap_delta_ci(base, base, n_resamples=1000, seed=42)
        assert zero_delta.point == 0.0
        assert zero_delta.low == 0.0
        assert zero_delta.high == 0.0

    def test_invalid_inputs_raise(self) -> None:
        with pytest.raises(ValueError):
            bootstrap_ci([])
        with pytest.raises(ValueError):
            bootstrap_ci([1.0], n_resamples=0)
        with pytest.raises(ValueError):
            paired_bootstrap_delta_ci([1.0, 0.0], [1.0])


class TestFinalMetricsAndPlotsIntegration:
    def test_compute_final_metrics_and_generate_plots(self, tmp_path: Path) -> None:
        bench_path = tmp_path / "benchmark.jsonl"
        runs_dir = tmp_path / "runs"
        runs_dir.mkdir()

        queries = [
            BenchmarkQuery(
                query_id=f"ans_{i}",
                question=f"Q{i}?",
                answer="$10",
                is_answerable=True,
                gold_spans=[CharSpan(doc_id="D1", start_char=0, end_char=20)],
            )
            for i in range(10)
        ] + [
            BenchmarkQuery(
                query_id=f"unans_{i}",
                question=f"U{i}?",
                answer="",
                is_answerable=False,
                gold_spans=[],
            )
            for i in range(4)
        ]
        bench_path.write_text(
            "\n".join(q.model_dump_json() for q in queries) + "\n", encoding="utf-8"
        )

        for cfg_name, acc_count, lat_ms in (
            ("fixed_dense_no_rerank", 3, 18.0),
            ("structure_dense_no_rerank", 6, 17.0),
        ):
            traces = []
            for idx, q in enumerate(queries):
                ok = idx < acc_count if q.is_answerable else True
                traces.append(
                    TraceRecord(
                        query_id=q.query_id,
                        candidate_pool_spans=[CharSpan(doc_id="D1", start_char=0, end_char=20)],
                        packed_context_spans=[CharSpan(doc_id="D1", start_char=0, end_char=15)],
                        oracle_correct=True,
                        rag_correct=ok,
                        rag_abstained=(not q.is_answerable),
                        t_embed_ms=lat_ms,
                        t_search_ms=1.5,
                        t_rerank_ms=0.0,
                        t_generate_ms=500.0,
                    )
                )
            (runs_dir / f"{cfg_name}.jsonl").write_text(
                "\n".join(t.model_dump_json() for t in traces) + "\n", encoding="utf-8"
            )

        metrics_path = tmp_path / "final_metrics.json"
        table_path = tmp_path / "final_results_table.md"
        payload = compute_final_metrics(
            benchmark_path=bench_path,
            runs_dir=runs_dir,
            oracle_path=tmp_path / "missing_oracle.jsonl",
            metrics_output_path=metrics_path,
            table_output_path=table_path,
            n_resamples=200,
            seed=42,
        )

        assert metrics_path.exists()
        assert table_path.exists()
        loaded = json.loads(metrics_path.read_text(encoding="utf-8"))
        assert len(loaded["configs"]) == 2
        assert loaded["configs"][1]["delta_answerable_accuracy_vs_baseline"]["point"] == (
            pytest.approx(0.3)
        )
        assert payload["n_queries"] == 14

        fig_dir = tmp_path / "figures"
        p1, p2 = generate_all_plots(metrics_path=metrics_path, figures_dir=fig_dir)
        assert p1.exists() and p1.stat().st_size > 1000
        assert p2.exists() and p2.stat().st_size > 1000
