"""Unit tests for PDF normalization, offset alignment, leakage checks, and oracle baseline."""

import json
from pathlib import Path

import pytest
from src.evaluation.oracle import (
    extract_oracle_context,
    grade_oracle_answer,
    is_abstention,
    run_oracle_baseline,
)
from src.ingestion.align_offsets import (
    align_evidence_span,
    build_whitespace_index,
    write_offset_audit,
)
from src.ingestion.build_benchmark import UnanswerableSpec, verify_no_leakage
from src.ingestion.parse_pdfs import normalize_text, resolve_pdf_url
from src.schemas import BenchmarkQuery, CharSpan


class TestParsePdfsHelpers:
    def test_normalize_text_collapses_spaces_and_newlines(self) -> None:
        raw = "Hello\u00a0  world\r\n\r\n\r\nNext\t\tline\u200b"
        assert normalize_text(raw) == "Hello world\n\nNext line"

    def test_resolve_pdf_url_unwraps_adobe_target(self) -> None:
        wrapped = (
            "https://www.adobe.com/pdf-page.html?"
            "pdfTarget=aHR0cHM6Ly93d3cuYWRvYmUuY29tL3Rlc3QucGRm"
        )
        assert resolve_pdf_url(wrapped) == "https://www.adobe.com/test.pdf"
        direct = "https://example.com/filing.pdf"
        assert resolve_pdf_url(direct) == direct


class TestOffsetAlignment:
    def test_exact_whitespace_normalized_alignment_preserves_original_offsets(self) -> None:
        doc_text = "Header\n\nRevenue   was\t$1,577   million in 2018.\nFooter"
        evidence = "Revenue was $1,577\nmillion in 2018."
        res = align_evidence_span("doc1", doc_text, evidence, query_id="q1")
        assert res.method == "exact_ws"
        assert res.similarity == 100.0
        assert doc_text[res.span.start_char : res.span.end_char] == (
            "Revenue   was\t$1,577   million in 2018."
        )

    def test_rapidfuzz_fallback_handles_pdf_token_glitches(self) -> None:
        doc_text = (
            "Intro paragraph.\n\n"
            "Consolidated Statement of Cash Flows\n"
            "Purchases of property, plant and equipment (1,577)\n\n"
            "Trailing notes."
        )
        evidence = (
            "Consolidated Statement of Cash Flow s\n"
            "Purchases of property, plant and equipment (1,577)"
        )
        res = align_evidence_span("doc1", doc_text, evidence, query_id="q2")
        assert res.method == "rapidfuzz"
        assert res.similarity > 90.0
        matched = doc_text[res.span.start_char : res.span.end_char]
        assert "1,577" in matched

    def test_whitespace_index_roundtrip(self) -> None:
        text = "  abc   def\nghi  "
        norm, idx_map = build_whitespace_index(text)
        assert norm == "abc def ghi"
        assert len(norm) == len(idx_map)
        assert text[idx_map[0] : idx_map[-1] + 1] == "abc   def\nghi"

    def test_write_offset_audit_flags_below_threshold(self, tmp_path: Path) -> None:
        audit_path = tmp_path / "offset_audit.md"
        res_ok = align_evidence_span("d1", "alpha beta gamma", "alpha beta gamma", query_id="q_ok")
        res_low = align_evidence_span(
            "d1",
            "alpha beta gamma delta epsilon",
            "alpha xxxx gamma yyyy epsilon",
            query_id="q_low",
        )
        flagged = write_offset_audit([res_ok, res_low], audit_path=audit_path, threshold=95.0)
        assert len(flagged) == 1
        assert flagged[0].query_id == "q_low"
        content = audit_path.read_text(encoding="utf-8")
        assert "q_low" in content
        assert "q_ok" not in content


class TestLeakageVerification:
    def test_rejects_comparative_prior_year_leakage(self, tmp_path: Path) -> None:
        (tmp_path / "WALMART_2020_10K.txt").write_text(
            "Walmart FY2020 revenue was $523,964 million.", encoding="utf-8"
        )
        records = [{"company": "Walmart", "doc_period": 2020}]
        bad_spec = (
            UnanswerableSpec(
                query_id="bad_1",
                question="What was Walmart's FY2019 revenue?",
                missing_entity="Walmart",
                missing_year=2019,
            ),
        )
        with pytest.raises(ValueError, match="Comparative prior-year leakage"):
            verify_no_leakage(bad_spec, records, parsed_dir=tmp_path)

    def test_rejects_out_of_corpus_entity_present_in_doc(self, tmp_path: Path) -> None:
        (tmp_path / "AMD_2022_10K.txt").write_text(
            "NVIDIA competes with AMD in GPUs.", encoding="utf-8"
        )
        records = [{"company": "AMD", "doc_period": 2022}]
        bad_spec = (
            UnanswerableSpec(
                query_id="bad_2",
                question="What was NVIDIA's FY2022 revenue?",
                missing_entity="NVIDIA",
                is_out_of_corpus_entity=True,
            ),
        )
        with pytest.raises(ValueError, match="Leakage detected"):
            verify_no_leakage(bad_spec, records, parsed_dir=tmp_path)


class TestOracleBaseline:
    def test_extract_oracle_context_and_grading(self, tmp_path: Path) -> None:
        doc_path = tmp_path / "3M_2018_10K.txt"
        doc_path.write_text(
            "Prefix text. CapEx was $1,577 million in FY2018. Suffix.", encoding="utf-8"
        )
        query = BenchmarkQuery(
            query_id="q1",
            question="What was FY2018 CapEx?",
            answer="$1577.00",
            is_answerable=True,
            gold_spans=[CharSpan(doc_id="3M_2018_10K", start_char=13, end_char=49)],
        )
        ctx = extract_oracle_context(query, parsed_dir=tmp_path)
        assert "CapEx was $1,577 million in FY2018." in ctx
        assert "Prefix" not in ctx

        abstained, ok, method = grade_oracle_answer(query, "The FY2018 CapEx was $1,577 million.")
        assert not abstained
        assert ok
        assert method == "numeric_match"

        assert is_abstention("ABSTAIN: Insufficient information in the provided context.")

    def test_run_oracle_baseline_writes_jsonl(self, tmp_path: Path) -> None:
        parsed_dir = tmp_path / "parsed"
        parsed_dir.mkdir()
        (parsed_dir / "DOC_1.txt").write_text("Revenue was $500 million.", encoding="utf-8")

        bench_path = tmp_path / "benchmark.jsonl"
        q_ans = BenchmarkQuery(
            query_id="q_ans",
            question="What was revenue?",
            answer="$500 million",
            is_answerable=True,
            gold_spans=[CharSpan(doc_id="DOC_1", start_char=0, end_char=25)],
        )
        q_unans = BenchmarkQuery(
            query_id="q_unans",
            question="What was Tesla revenue?",
            answer="",
            is_answerable=False,
            gold_spans=[],
        )
        bench_path.write_text(
            q_ans.model_dump_json() + "\n" + q_unans.model_dump_json() + "\n",
            encoding="utf-8",
        )

        def fake_generator(_sys: str, user: str) -> tuple[str, float]:
            if "DOC_1" in user:
                return "$500 million", 12.3
            return "ABSTAIN: Insufficient information in the provided context.", 8.1

        out_path = tmp_path / "oracle_baseline.jsonl"
        results = run_oracle_baseline(
            benchmark_path=bench_path,
            parsed_dir=parsed_dir,
            output_path=out_path,
            generator=fake_generator,
        )
        assert len(results) == 2
        lines = [json.loads(line) for line in out_path.read_text(encoding="utf-8").splitlines()]
        assert lines[0]["oracle_correct"] is True
        assert lines[0]["oracle_abstained"] is False
        assert lines[1]["oracle_correct"] is True
        assert lines[1]["oracle_abstained"] is True
