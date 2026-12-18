"""Unit tests for judge calibration, Cohen's kappa, split config, and sensitivity."""

import csv
import json
from pathlib import Path

import pytest
from src.evaluation.classifier import FailureMode
from src.evaluation.judge_calibration import (
    CSV_COLUMNS,
    compute_binary_metrics,
    compute_cohens_kappa,
    export_calibration_csv,
    score_calibration_csv,
)
from src.evaluation.oracle import (
    judge_rag_output,
    resolve_generator_config,
    resolve_judge_config,
)
from src.evaluation.sensitivity import (
    compute_threshold_sensitivity,
    export_residual_audit_sample,
)
from src.runner import SWEEP_CONFIGS, SweepConfig, evaluate_cached_generation
from src.schemas import BenchmarkQuery, CharSpan, TraceRecord


class TestCohensKappaAndMetrics:
    def test_perfect_agreement_returns_one(self) -> None:
        human = [1, 0, 1, 1, 0, 0, 1, 0]
        judge = [1, 0, 1, 1, 0, 0, 1, 0]
        assert compute_cohens_kappa(human, judge) == pytest.approx(1.0)

        m = compute_binary_metrics(human, judge)
        assert m.accuracy == pytest.approx(1.0)
        assert m.precision == pytest.approx(1.0)
        assert m.recall == pytest.approx(1.0)
        assert m.cohens_kappa == pytest.approx(1.0)

    def test_chance_agreement_returns_zero(self) -> None:
        # Independent 50/50 predictions: TP=2, FP=2, FN=2, TN=2 -> p_o=0.5, p_e=0.5 -> kappa=0.0
        human = [1, 1, 1, 1, 0, 0, 0, 0]
        judge = [1, 1, 0, 0, 1, 1, 0, 0]
        assert compute_cohens_kappa(human, judge) == pytest.approx(0.0)

    def test_systematic_disagreement_is_negative(self) -> None:
        human = [1, 1, 0, 0, 1, 0]
        judge = [0, 0, 1, 1, 0, 1]
        assert compute_cohens_kappa(human, judge) == pytest.approx(-1.0)

    def test_skewed_class_distribution_kappa_below_accuracy(self) -> None:
        # 90 negatives, 10 positives: judge predicts all 0 -> p_o=0.90, p_e=0.90 -> kappa=0.0
        human = [1] * 10 + [0] * 90
        judge = [0] * 100
        assert compute_cohens_kappa(human, judge) == pytest.approx(0.0)

        # 90 negatives, 10 positives: TP=6, FP=4, FN=4, TN=86
        # p_o = 0.92, p_h1=0.10, p_j1=0.10, p_e = 0.01 + 0.81 = 0.82
        # kappa = (0.92 - 0.82) / (1 - 0.82) = 0.10 / 0.18 = 5/9
        judge_skew = [1] * 6 + [0] * 4 + [1] * 4 + [0] * 86
        m = compute_binary_metrics(human, judge_skew)
        assert m.accuracy == pytest.approx(0.92)
        assert m.precision == pytest.approx(0.60)
        assert m.recall == pytest.approx(0.60)
        assert m.cohens_kappa == pytest.approx(5.0 / 9.0)

    def test_degenerate_all_single_class_agreement(self) -> None:
        assert compute_cohens_kappa([1, 1, 1], [1, 1, 1]) == pytest.approx(1.0)
        assert compute_cohens_kappa([0, 0, 0], [0, 0, 0]) == pytest.approx(1.0)


class TestCalibrationStratificationAndScoring:
    def _build_fixture(self, tmp_path: Path) -> tuple[Path, Path]:
        bench_path = tmp_path / "benchmark.jsonl"
        runs_dir = tmp_path / "runs"
        runs_dir.mkdir()

        queries: list[BenchmarkQuery] = []
        for i in range(25):
            queries.append(
                BenchmarkQuery(
                    query_id=f"ans_{i:02d}",
                    question=f"Answerable question {i}?",
                    answer=f"${100 + i}",
                    is_answerable=True,
                    gold_spans=[CharSpan(doc_id="DOC_A", start_char=0, end_char=50)],
                )
            )
        for i in range(10):
            queries.append(
                BenchmarkQuery(
                    query_id=f"unans_{i:02d}",
                    question=f"Unanswerable question {i}?",
                    answer="",
                    is_answerable=False,
                    gold_spans=[],
                )
            )

        bench_path.write_text(
            "\n".join(q.model_dump_json() for q in queries) + "\n", encoding="utf-8"
        )

        for cfg_idx, cfg in enumerate(SWEEP_CONFIGS):
            traces: list[TraceRecord] = []
            for q_idx, q in enumerate(queries):
                if q.is_answerable:
                    rag_ok = (q_idx + cfg_idx) % 2 == 0
                    abstained = False
                    ans = q.answer if rag_ok else "wrong answer"
                else:
                    abstained = q_idx % 2 == 0
                    rag_ok = abstained
                    ans = "ABSTAIN: Insufficient info." if abstained else "hallucinated $99"
                traces.append(
                    TraceRecord(
                        query_id=q.query_id,
                        candidate_pool_spans=[CharSpan(doc_id="DOC_A", start_char=0, end_char=50)],
                        packed_context_spans=[CharSpan(doc_id="DOC_A", start_char=0, end_char=50)],
                        oracle_correct=True,
                        rag_correct=rag_ok,
                        rag_abstained=abstained,
                        model_answer=ans,
                        judge_method="llm_judge",
                    )
                )
            (runs_dir / f"{cfg.name}.jsonl").write_text(
                "\n".join(t.model_dump_json() for t in traces) + "\n", encoding="utf-8"
            )
        return bench_path, runs_dir

    def test_export_100_stratified_50_50_dev_test_and_score(self, tmp_path: Path) -> None:
        bench_path, runs_dir = self._build_fixture(tmp_path)
        csv_path = tmp_path / "judge_calibration_100.csv"
        report_path = tmp_path / "judge_calibration_report.md"

        sampled1 = export_calibration_csv(
            benchmark_path=bench_path, runs_dir=runs_dir, output_path=csv_path, total=100, seed=42
        )
        sampled2 = export_calibration_csv(
            benchmark_path=bench_path, runs_dir=runs_dir, output_path=csv_path, total=100, seed=42
        )
        assert [r["trace_uid"] for r in sampled1] == [r["trace_uid"] for r in sampled2]

        with csv_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            assert tuple(reader.fieldnames or ()) == CSV_COLUMNS
            rows = list(reader)

        assert len(rows) == 100
        dev_rows = [r for r in rows if r["split"] == "dev"]
        test_rows = [r for r in rows if r["split"] == "test"]
        assert len(dev_rows) == 50
        assert len(test_rows) == 50
        assert all(r["human_correct"] == "" for r in rows)

        # Both splits must contain answerable passes, answerable failures, and unanswerables
        for split_rows in (dev_rows, test_rows):
            ans_pass = sum(
                1
                for r in split_rows
                if r["is_answerable"] == "True" and r["llm_judge_correct"] == "1"
            )
            ans_fail = sum(
                1
                for r in split_rows
                if r["is_answerable"] == "True" and r["llm_judge_correct"] == "0"
            )
            unans = sum(1 for r in split_rows if r["is_answerable"] == "False")
            assert ans_pass > 0
            assert ans_fail > 0
            assert unans > 0

        # Scoring before labeling must fail cleanly
        with pytest.raises(ValueError, match="human_correct"):
            score_calibration_csv(csv_path=csv_path, report_path=report_path)

        # Label dev perfectly and test with 2 flips -> verify separate dev/test reporting
        for idx, r in enumerate(rows):
            j = r["llm_judge_correct"]
            if r["split"] == "test" and idx % 25 == 0:
                r["human_correct"] = "0" if j == "1" else "1"
            else:
                r["human_correct"] = j

        with csv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(CSV_COLUMNS))
            writer.writeheader()
            writer.writerows(rows)

        metrics = score_calibration_csv(csv_path=csv_path, report_path=report_path)
        assert metrics["dev"].cohens_kappa == pytest.approx(1.0)
        assert metrics["test"].cohens_kappa < 1.0
        assert report_path.exists()
        assert "test" in report_path.read_text(encoding="utf-8")


class TestSplitConfigCheckpointAndSensitivity:
    def test_split_generator_and_cross_family_judge_enforcement(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr("src.evaluation.oracle.load_dotenv", lambda: False)
        monkeypatch.delenv("GENERATOR_MODEL", raising=False)
        monkeypatch.setenv("GENERATOR_PROVIDER", "ollama")
        monkeypatch.setenv("OLLAMA_MODEL", "gemma3:12b")
        monkeypatch.setenv("JUDGE_PROVIDER", "gemini")
        monkeypatch.setenv("JUDGE_MODEL", "gemini-3.5-flash-lite")
        monkeypatch.setenv("GEMINI_API_KEY", "test-key")

        gen_cfg = resolve_generator_config()
        judge_cfg = resolve_judge_config(generator_config=gen_cfg)
        assert gen_cfg.provider == "ollama"
        assert gen_cfg.model == "gemma3:12b"
        assert judge_cfg.provider == "gemini"
        assert judge_cfg.model == "gemini-3.5-flash-lite"

        # Same model family as generator must raise
        monkeypatch.setenv("JUDGE_PROVIDER", "groq")
        monkeypatch.setenv("JUDGE_MODEL", "gemma2-9b-it")
        monkeypatch.setenv("GROQ_API_KEY", "test-key")
        with pytest.raises(ValueError, match="shares model family"):
            resolve_judge_config(generator_config=gen_cfg)

    def test_judge_rag_output_parses_structured_verdict(self) -> None:
        q = BenchmarkQuery(
            query_id="q1",
            question="What was CapEx?",
            answer="$1577.00",
            is_answerable=True,
            gold_spans=[],
        )

        def fake_judge(_sys: str, _usr: str) -> tuple[str, float]:
            return "ABSTAINED: NO\nVERDICT: CORRECT", 5.0

        abstained, correct, method = judge_rag_output(q, "$1,577 million", judge_fn=fake_judge)
        assert not abstained
        assert correct
        assert method == "llm_judge"

    def test_cached_generation_checkpoint_resume_skips_completed_queries(
        self, tmp_path: Path
    ) -> None:
        parsed_dir = tmp_path / "parsed"
        parsed_dir.mkdir()
        (parsed_dir / "DOC_1.txt").write_text("Revenue was $100M in FY2022.", encoding="utf-8")

        runs_dir = tmp_path / "runs"
        runs_dir.mkdir()

        queries = [
            BenchmarkQuery(
                query_id="q1",
                question="What was revenue?",
                answer="$100M",
                is_answerable=True,
                gold_spans=[CharSpan(doc_id="DOC_1", start_char=0, end_char=27)],
            ),
            BenchmarkQuery(
                query_id="q2",
                question="What was FY2029 revenue?",
                answer="",
                is_answerable=False,
                gold_spans=[],
            ),
        ]

        cfg = SweepConfig("fixed", "dense", False)
        base_traces = [
            TraceRecord(
                query_id="q1",
                candidate_pool_spans=[CharSpan(doc_id="DOC_1", start_char=0, end_char=27)],
                packed_context_spans=[CharSpan(doc_id="DOC_1", start_char=0, end_char=27)],
                oracle_correct=True,
                rag_correct=False,
                t_embed_ms=11.0,
                t_search_ms=1.5,
            ),
            TraceRecord(
                query_id="q2",
                candidate_pool_spans=[CharSpan(doc_id="DOC_1", start_char=0, end_char=27)],
                packed_context_spans=[CharSpan(doc_id="DOC_1", start_char=0, end_char=27)],
                oracle_correct=False,
                rag_correct=False,
                t_embed_ms=12.0,
                t_search_ms=1.2,
            ),
        ]
        (runs_dir / f"{cfg.name}.jsonl").write_text(
            "\n".join(t.model_dump_json() for t in base_traces) + "\n", encoding="utf-8"
        )

        # Pre-seed checkpoint with q1 already done
        ckpt_trace = base_traces[0].model_copy(
            update={
                "rag_correct": True,
                "model_answer": "$100M",
                "judge_method": "llm_judge",
                "t_generate_ms": 50.0,
            }
        )
        (runs_dir / f"{cfg.name}.ckpt.jsonl").write_text(
            ckpt_trace.model_dump_json() + "\n", encoding="utf-8"
        )

        called_questions: list[str] = []

        def fake_gen(_sys: str, usr: str) -> tuple[str, float]:
            called_questions.append(usr)
            return "ABSTAIN: Insufficient information in the provided context.", 42.0

        def fake_judge(_sys: str, _usr: str) -> tuple[str, float]:
            return "ABSTAINED: YES", 10.0

        evaluate_cached_generation(
            cfg,
            queries,
            generator=fake_gen,
            judge_fn=fake_judge,
            oracle_map={"q1": True, "q2": True},
            runs_dir=runs_dir,
            parsed_dir=parsed_dir,
        )

        # Only q2 should have been sent to generator (q1 resumed from checkpoint)
        assert len(called_questions) == 1
        assert "FY2029" in called_questions[0]
        assert not (runs_dir / f"{cfg.name}.ckpt.jsonl").exists()

        final_lines = [
            TraceRecord.model_validate_json(line)
            for line in (runs_dir / f"{cfg.name}.jsonl").read_text(encoding="utf-8").splitlines()
        ]
        assert final_lines[0].rag_correct is True
        assert final_lines[0].t_embed_ms == 11.0
        assert final_lines[1].rag_abstained is True
        assert final_lines[1].rag_correct is True

    def test_sensitivity_and_residual_audit_export(self, tmp_path: Path) -> None:
        parsed_dir = tmp_path / "parsed"
        parsed_dir.mkdir()
        (parsed_dir / "DOC_A.txt").write_text(
            "Segment revenue was $250M in FY2022 and cost was $150M.", encoding="utf-8"
        )

        bench_path = tmp_path / "benchmark.jsonl"
        q = BenchmarkQuery(
            query_id="q_res",
            question="What was FY2022 revenue?",
            answer="$250M",
            is_answerable=True,
            gold_spans=[CharSpan(doc_id="DOC_A", start_char=0, end_char=50)],
        )
        bench_path.write_text(q.model_dump_json() + "\n", encoding="utf-8")

        runs_dir = tmp_path / "runs"
        runs_dir.mkdir()
        # Recall = 20/50 = 0.40 -> RESIDUAL at 0.3, RETRIEVAL_MISS at 0.5 and 0.7
        # Wait: let's make packed recall 0.60 so it's RESIDUAL at 0.3 and 0.5, CUTOFF_DROP at 0.7!
        tr = TraceRecord(
            query_id="q_res",
            candidate_pool_spans=[CharSpan(doc_id="DOC_A", start_char=0, end_char=45)],
            packed_context_spans=[CharSpan(doc_id="DOC_A", start_char=0, end_char=30)],
            oracle_correct=True,
            rag_correct=False,
            model_answer="$150M",
            judge_method="llm_judge",
        )
        (runs_dir / "fixed_dense_no_rerank.jsonl").write_text(
            tr.model_dump_json() + "\n", encoding="utf-8"
        )

        sens_path = tmp_path / "threshold_sensitivity.md"
        audit_path = tmp_path / "residual_audit_sample.md"

        res = compute_threshold_sensitivity(
            benchmark_path=bench_path, runs_dir=runs_dir, output_path=sens_path
        )
        assert res[0.3]["fixed_dense_no_rerank"][FailureMode.RESIDUAL_GROUNDED_FAILURE] == 1
        assert res[0.5]["fixed_dense_no_rerank"][FailureMode.RESIDUAL_GROUNDED_FAILURE] == 1
        assert res[0.7]["fixed_dense_no_rerank"][FailureMode.RERANKER_CUTOFF_DROP] == 1

        exported = export_residual_audit_sample(
            benchmark_path=bench_path,
            runs_dir=runs_dir,
            parsed_dir=parsed_dir,
            output_path=audit_path,
            threshold=0.5,
            max_samples=25,
        )
        assert len(exported) == 1
        audit_txt = audit_path.read_text(encoding="utf-8")
        assert "What was FY2022 revenue?" in audit_txt
        assert "$150M" in audit_txt
        assert json.loads(tr.model_dump_json())["query_id"] == "q_res"
