"""Unit tests for FixedTokenChunker and StructureAwareChunker."""

import pytest
from src.retrieval.chunkers import FixedTokenChunker, StructureAwareChunker


class TestFixedTokenChunker:
    def test_exact_character_reconstruction_including_unicode_and_symbols(self) -> None:
        doc_text = (
            "Item 1. Business — Overview of 3M’s global operations (€1,577M).\n"
            "Consolidated revenues grew +12.5% year-over-year across EMEA & APAC.\n"
        ) * 15
        chunker = FixedTokenChunker(chunk_size=32, overlap=8)
        chunks = chunker.chunk_document("doc_unicode", doc_text)

        assert len(chunks) > 2
        for ch in chunks:
            assert doc_text[ch.start_char : ch.end_char] == ch.text
            assert ch.token_count <= 32
            assert ch.doc_id == "doc_unicode"

    def test_overlap_advances_progressively(self) -> None:
        doc_text = " ".join(f"tok{i}" for i in range(120))
        chunker = FixedTokenChunker(chunk_size=40, overlap=10)
        chunks = chunker.chunk_document("d1", doc_text)
        assert len(chunks) >= 3
        for prev, curr in zip(chunks, chunks[1:], strict=False):
            assert curr.start_char > prev.start_char
            assert curr.start_char < prev.end_char  # overlapping window
            assert doc_text[curr.start_char : curr.end_char] == curr.text

    def test_invalid_params_raise(self) -> None:
        with pytest.raises(ValueError):
            FixedTokenChunker(chunk_size=0)
        with pytest.raises(ValueError):
            FixedTokenChunker(chunk_size=32, overlap=32)


class TestStructureAwareChunker:
    def test_exact_character_reconstruction_and_atomic_table(self) -> None:
        doc_text = (
            "# Financial Results\n\n"
            "This introductory paragraph summarizes annual performance across segments.\n\n"
            "| Metric | FY2022 | FY2023 |\n"
            "| --- | ---: | ---: |\n"
            "| Revenue | $1,000 | $1,250 |\n"
            "| Operating Income | $200 | $275 |\n"
            "| Net Income | $150 | $210 |\n\n"
            "## Liquidity\n\n"
            "Cash and cash equivalents remained strong at year end.\n"
        )
        chunker = StructureAwareChunker(max_tokens=120)
        chunks = chunker.chunk_document("sec_10k", doc_text)

        assert len(chunks) >= 2
        for ch in chunks:
            assert doc_text[ch.start_char : ch.end_char] == ch.text
            assert ch.token_count <= 120

        # The full 5-line Markdown table must appear intact inside a single chunk
        table_rows = [
            "| Metric | FY2022 | FY2023 |",
            "| Revenue | $1,000 | $1,250 |",
            "| Operating Income | $200 | $275 |",
            "| Net Income | $150 | $210 |",
        ]
        assert any(all(row in ch.text for row in table_rows) for ch in chunks)

    def test_oversized_table_splits_only_on_row_boundaries(self) -> None:
        rows = ["| Line Item | FY2022 | FY2023 |", "| --- | ---: | ---: |"]
        for idx in range(25):
            rows.append(
                f"| Operating Segment Metric Row {idx:02d} | ${100 + idx}M | ${120 + idx}M |"
            )
        doc_text = "\n".join(rows)

        chunker = StructureAwareChunker(max_tokens=80)
        chunks = chunker.chunk_document("big_table", doc_text)

        assert len(chunks) > 2
        for ch in chunks:
            assert doc_text[ch.start_char : ch.end_char] == ch.text
            assert ch.token_count <= 80
            # Every line inside every chunk must be a complete row (starts and ends with '|')
            for line in ch.text.splitlines():
                assert line.startswith("|") and line.endswith("|")

    def test_oversized_narrative_paragraph_splits_cleanly(self) -> None:
        doc_text = " ".join(
            f"Sentence {i} discusses revenue growth of {i}.5% in fiscal year 2023."
            for i in range(40)
        )
        chunker = StructureAwareChunker(max_tokens=64)
        chunks = chunker.chunk_document("long_para", doc_text)

        assert len(chunks) > 3
        for ch in chunks:
            assert doc_text[ch.start_char : ch.end_char] == ch.text
            assert ch.token_count <= 64
