"""Fixed-token and structure-aware document chunkers with exact character offsets."""

from __future__ import annotations

import re
from functools import lru_cache

import tiktoken
from pydantic import BaseModel, Field, model_validator

from src.schemas import CharSpan


class Chunk(BaseModel):
    """A document chunk with exact character provenance in its source document."""

    chunk_id: str
    doc_id: str
    start_char: int = Field(ge=0)
    end_char: int = Field(ge=0)
    text: str
    token_count: int = Field(ge=0)

    @model_validator(mode="after")
    def _validate_bounds(self) -> Chunk:
        if self.end_char < self.start_char:
            raise ValueError(
                f"end_char ({self.end_char}) must be >= start_char ({self.start_char})"
            )
        return self

    def to_char_span(self) -> CharSpan:
        """Convert this chunk's provenance to a ``CharSpan``."""
        return CharSpan(
            doc_id=self.doc_id,
            start_char=self.start_char,
            end_char=self.end_char,
        )


@lru_cache(maxsize=16)
def _get_encoding(tokenizer_name: str) -> tiktoken.Encoding:
    try:
        return tiktoken.get_encoding(tokenizer_name)
    except ValueError:
        return tiktoken.encoding_for_model(tokenizer_name)


def _count_tokens(text: str, encoding: tiktoken.Encoding) -> int:
    return len(encoding.encode(text, disallowed_special=()))


def _build_byte_to_char_map(text: str) -> dict[int, int]:
    """Map every valid UTF-8 byte boundary offset in ``text`` to its character index."""
    byte_to_char: dict[int, int] = {0: 0}
    byte_pos = 0
    for char_idx, ch in enumerate(text):
        byte_pos += len(ch.encode("utf-8"))
        byte_to_char[byte_pos] = char_idx + 1
    return byte_to_char


def _slice_by_tokens(
    text: str,
    base_offset: int,
    encoding: tiktoken.Encoding,
    chunk_size: int,
    overlap: int,
) -> list[tuple[int, int, str, int]]:
    """Slice ``text`` into exact character ranges bounded by ``chunk_size`` tokens."""
    if not text:
        return []

    tokens = encoding.encode(text, disallowed_special=())
    if not tokens:
        return []

    token_bytes = encoding.decode_tokens_bytes(tokens)
    tok_byte_starts = [0]
    acc = 0
    for tb in token_bytes:
        acc += len(tb)
        tok_byte_starts.append(acc)

    byte_to_char = _build_byte_to_char_map(text)
    num_tokens = len(tokens)
    slices: list[tuple[int, int, str, int]] = []
    start_tok = 0

    while start_tok < num_tokens:
        # Ensure start_tok sits on a valid UTF-8 character boundary.
        while start_tok < num_tokens and tok_byte_starts[start_tok] not in byte_to_char:
            start_tok += 1
        if start_tok >= num_tokens:
            break

        end_tok = min(start_tok + chunk_size, num_tokens)
        # Step back at most a few tokens if end_tok splits a multi-byte UTF-8 char.
        while end_tok > start_tok and tok_byte_starts[end_tok] not in byte_to_char:
            end_tok -= 1
        if end_tok == start_tok:
            end_tok = min(start_tok + 1, num_tokens)
            while end_tok < num_tokens and tok_byte_starts[end_tok] not in byte_to_char:
                end_tok += 1

        rel_start = byte_to_char[tok_byte_starts[start_tok]]
        rel_end = byte_to_char[tok_byte_starts[end_tok]]
        if rel_end > rel_start:
            chunk_text = text[rel_start:rel_end]
            slices.append(
                (
                    base_offset + rel_start,
                    base_offset + rel_end,
                    chunk_text,
                    end_tok - start_tok,
                )
            )

        if end_tok >= num_tokens:
            break

        step = max(1, (end_tok - start_tok) - overlap)
        next_start = start_tok + step
        while next_start > start_tok and tok_byte_starts[next_start] not in byte_to_char:
            next_start -= 1
        if next_start <= start_tok:
            next_start = end_tok
        start_tok = next_start

    return slices


class FixedTokenChunker:
    """Slice documents into fixed-size token windows with exact character provenance."""

    def __init__(
        self,
        chunk_size: int = 512,
        overlap: int = 64,
        tokenizer_name: str = "cl100k_base",
    ) -> None:
        if chunk_size <= 0:
            raise ValueError(f"chunk_size must be positive, got {chunk_size}")
        if not 0 <= overlap < chunk_size:
            raise ValueError(f"overlap must satisfy 0 <= overlap < chunk_size, got {overlap}")
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.tokenizer_name = tokenizer_name
        self.encoding = _get_encoding(tokenizer_name)

    def chunk_document(self, doc_id: str, text: str) -> list[Chunk]:
        """Split ``text`` into overlapping token windows with exact ``[start_char, end_char)``."""
        raw_slices = _slice_by_tokens(
            text=text,
            base_offset=0,
            encoding=self.encoding,
            chunk_size=self.chunk_size,
            overlap=self.overlap,
        )
        return [
            Chunk(
                chunk_id=f"{doc_id}::fixed::{idx}",
                doc_id=doc_id,
                start_char=start_c,
                end_char=end_c,
                text=chunk_text,
                token_count=tok_count,
            )
            for idx, (start_c, end_c, chunk_text, tok_count) in enumerate(raw_slices)
        ]


_MD_HEADER_RE = re.compile(r"^\s{0,3}#{1,6}\s+\S")
_SEC_HEADER_RE = re.compile(
    r"^(?:"
    r"ITEM\s+\d+[A-Z]?(?:\.|:|\b)|"
    r"PART\s+[IVX]+\b|"
    r"NOTE\s+\d+(?:\.|:|\b)|"
    r"Table of Contents$|"
    r"Consolidated\s+(?:Statements?|Balance\s+Sheets?|Cash\s+Flows?)"
    r")",
    re.IGNORECASE,
)
_PIPE_TABLE_RE = re.compile(r"^\s*\|.*\|\s*$")
_ASCII_BORDER_RE = re.compile(r"^\s*\+[-=+:]+\+\s*$")
_ASCII_SEP_RE = re.compile(r"^\s*[-:| ]{3,}\s*$")
_NUMERIC_ROW_RE = re.compile(r"(?:\$\s*[\d,.]+|\([\d,.]+\)|\b\d{1,3}(?:,\d{3})+\b|\d+\.\d+%)")


def _is_header_line(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return False
    if _MD_HEADER_RE.match(stripped) or _SEC_HEADER_RE.match(stripped):
        return True
    if (
        len(stripped) <= 85
        and any(c.isalpha() for c in stripped)
        and stripped == stripped.upper()
        and not _NUMERIC_ROW_RE.search(stripped)
        and not stripped.startswith("|")
    ):
        return True
    return False


def _is_table_line(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return False
    if _PIPE_TABLE_RE.match(stripped) or _ASCII_BORDER_RE.match(stripped):
        return True
    if "|" in stripped and stripped.count("|") >= 2:
        return True
    return False


def _segment_lines(text: str) -> list[tuple[str, int, int]]:
    """Segment ``text`` into structural blocks: (kind, start_char, end_char)."""
    lines_with_offsets: list[tuple[int, int, str]] = []
    pos = 0
    for line in text.splitlines(keepends=True):
        lines_with_offsets.append((pos, pos + len(line), line))
        pos += len(line)

    blocks: list[tuple[str, int, int]] = []
    i = 0
    n = len(lines_with_offsets)

    while i < n:
        l_start, l_end, line = lines_with_offsets[i]
        if not line.strip():
            i += 1
            continue

        # 1. Explicit Markdown / ASCII table block
        if _is_table_line(line):
            b_start = l_start
            b_end = l_end
            j = i + 1
            while j < n:
                _, nxt_end, nxt_line = lines_with_offsets[j]
                if _is_table_line(nxt_line) or _ASCII_SEP_RE.match(nxt_line.strip()):
                    b_end = nxt_end
                    j += 1
                else:
                    break
            # Trim trailing newline from block span so text matches cleanly
            while b_end > b_start and text[b_end - 1] in ("\n", "\r"):
                b_end -= 1
            if b_end > b_start:
                blocks.append(("table", b_start, b_end))
            i = j
            continue

        # 2. Section header line
        if _is_header_line(line):
            b_end = l_end
            while b_end > l_start and text[b_end - 1] in ("\n", "\r"):
                b_end -= 1
            if b_end > l_start:
                blocks.append(("header", l_start, b_end))
            i += 1
            continue

        # 3. Narrative paragraph (until blank line, header, or table)
        b_start = l_start
        b_end = l_end
        j = i + 1
        while j < n:
            _, nxt_end, nxt_line = lines_with_offsets[j]
            if not nxt_line.strip() or _is_table_line(nxt_line) or _is_header_line(nxt_line):
                break
            b_end = nxt_end
            j += 1
        while b_end > b_start and text[b_end - 1] in ("\n", "\r"):
            b_end -= 1
        if b_end > b_start:
            blocks.append(("paragraph", b_start, b_end))
        i = j

    return blocks


class StructureAwareChunker:
    """Chunk documents along section/header and atomic table boundaries."""

    def __init__(
        self,
        max_tokens: int = 512,
        tokenizer_name: str = "cl100k_base",
    ) -> None:
        if max_tokens <= 0:
            raise ValueError(f"max_tokens must be positive, got {max_tokens}")
        self.max_tokens = max_tokens
        self.tokenizer_name = tokenizer_name
        self.encoding = _get_encoding(tokenizer_name)

    def _split_table_by_rows(
        self,
        text: str,
        t_start: int,
        t_end: int,
    ) -> list[tuple[int, int]]:
        """Split an oversized table strictly on line/row boundaries."""
        table_sub = text[t_start:t_end]
        row_spans: list[tuple[int, int]] = []
        pos = t_start
        for line in table_sub.splitlines(keepends=True):
            line_end = pos + len(line)
            trimmed_end = line_end
            while trimmed_end > pos and text[trimmed_end - 1] in ("\n", "\r"):
                trimmed_end -= 1
            if trimmed_end > pos:
                row_spans.append((pos, trimmed_end))
            pos = line_end

        if not row_spans:
            return []

        chunks: list[tuple[int, int]] = []
        cur_s, cur_e = row_spans[0]
        for r_s, r_e in row_spans[1:]:
            candidate = text[cur_s:r_e]
            if _count_tokens(candidate, self.encoding) <= self.max_tokens:
                cur_e = r_e
            else:
                chunks.append((cur_s, cur_e))
                cur_s, cur_e = r_s, r_e
        chunks.append((cur_s, cur_e))

        # Edge case: if a single row itself exceeds max_tokens, fall back to token slice
        final_spans: list[tuple[int, int]] = []
        for s, e in chunks:
            if _count_tokens(text[s:e], self.encoding) <= self.max_tokens:
                final_spans.append((s, e))
            else:
                for sub_s, sub_e, _, _ in _slice_by_tokens(
                    text[s:e], s, self.encoding, self.max_tokens, overlap=0
                ):
                    final_spans.append((sub_s, sub_e))
        return final_spans

    def _split_oversized_paragraph(
        self,
        text: str,
        p_start: int,
        p_end: int,
    ) -> list[tuple[int, int]]:
        """Split an oversized paragraph cleanly along sentence or token boundaries."""
        sub = text[p_start:p_end]
        if _count_tokens(sub, self.encoding) <= self.max_tokens:
            return [(p_start, p_end)]

        sent_spans: list[tuple[int, int]] = []
        last = 0
        for m in re.finditer(r"(?<=[.!?])\s+", sub):
            end = m.start()
            if end > last:
                sent_spans.append((p_start + last, p_start + end))
            last = m.end()
        if last < len(sub):
            sent_spans.append((p_start + last, p_end))

        if len(sent_spans) <= 1:
            return [
                (sub_s, sub_e)
                for sub_s, sub_e, _, _ in _slice_by_tokens(
                    sub, p_start, self.encoding, self.max_tokens, overlap=0
                )
            ]

        grouped: list[tuple[int, int]] = []
        cur_s: int | None = None
        cur_e: int | None = None
        for s_s, s_e in sent_spans:
            if cur_s is None:
                if _count_tokens(text[s_s:s_e], self.encoding) <= self.max_tokens:
                    cur_s, cur_e = s_s, s_e
                else:
                    for sub_s, sub_e, _, _ in _slice_by_tokens(
                        text[s_s:s_e], s_s, self.encoding, self.max_tokens, overlap=0
                    ):
                        grouped.append((sub_s, sub_e))
            else:
                if _count_tokens(text[cur_s:s_e], self.encoding) <= self.max_tokens:
                    cur_e = s_e
                else:
                    grouped.append((cur_s, cur_e))
                    if _count_tokens(text[s_s:s_e], self.encoding) <= self.max_tokens:
                        cur_s, cur_e = s_s, s_e
                    else:
                        for sub_s, sub_e, _, _ in _slice_by_tokens(
                            text[s_s:s_e], s_s, self.encoding, self.max_tokens, overlap=0
                        ):
                            grouped.append((sub_s, sub_e))
                        cur_s, cur_e = None, None
        if cur_s is not None and cur_e is not None:
            grouped.append((cur_s, cur_e))
        return grouped

    def chunk_document(self, doc_id: str, text: str) -> list[Chunk]:
        """Chunk ``text`` along section/table structure with exact ``[start_char, end_char)``."""
        blocks = _segment_lines(text)
        if not blocks:
            return []

        raw_spans: list[tuple[int, int]] = []
        cur_s: int | None = None
        cur_e: int | None = None
        cur_has_body = False

        def _flush() -> None:
            nonlocal cur_s, cur_e, cur_has_body
            if cur_s is not None and cur_e is not None:
                raw_spans.append((cur_s, cur_e))
            cur_s = None
            cur_e = None
            cur_has_body = False

        for kind, b_start, b_end in blocks:
            block_toks = _count_tokens(text[b_start:b_end], self.encoding)

            if kind == "header":
                min_flush_tokens = min(48, self.max_tokens // 2)
                if cur_has_body and cur_s is not None and cur_e is not None:
                    if _count_tokens(text[cur_s:cur_e], self.encoding) >= min_flush_tokens:
                        _flush()
                if cur_s is None:
                    if block_toks <= self.max_tokens:
                        cur_s, cur_e = b_start, b_end
                    else:
                        for sub_s, sub_e in self._split_oversized_paragraph(text, b_start, b_end):
                            raw_spans.append((sub_s, sub_e))
                else:
                    merged_toks = _count_tokens(text[cur_s:b_end], self.encoding)
                    if merged_toks <= self.max_tokens:
                        cur_e = b_end
                    else:
                        _flush()
                        cur_s, cur_e = b_start, b_end
                continue

            if kind == "table":
                if block_toks > self.max_tokens:
                    _flush()
                    for sub_s, sub_e in self._split_table_by_rows(text, b_start, b_end):
                        raw_spans.append((sub_s, sub_e))
                    continue

                if cur_s is not None:
                    merged_toks = _count_tokens(text[cur_s:b_end], self.encoding)
                    if merged_toks <= self.max_tokens:
                        cur_e = b_end
                        cur_has_body = True
                    else:
                        _flush()
                        cur_s, cur_e = b_start, b_end
                        cur_has_body = True
                else:
                    cur_s, cur_e = b_start, b_end
                    cur_has_body = True
                continue

            # Paragraph block
            if block_toks > self.max_tokens:
                _flush()
                for sub_s, sub_e in self._split_oversized_paragraph(text, b_start, b_end):
                    raw_spans.append((sub_s, sub_e))
                continue

            if cur_s is not None:
                merged_toks = _count_tokens(text[cur_s:b_end], self.encoding)
                if merged_toks <= self.max_tokens:
                    cur_e = b_end
                    cur_has_body = True
                else:
                    _flush()
                    cur_s, cur_e = b_start, b_end
                    cur_has_body = True
            else:
                cur_s, cur_e = b_start, b_end
                cur_has_body = True

        _flush()

        return [
            Chunk(
                chunk_id=f"{doc_id}::structure::{idx}",
                doc_id=doc_id,
                start_char=s,
                end_char=e,
                text=text[s:e],
                token_count=_count_tokens(text[s:e], self.encoding),
            )
            for idx, (s, e) in enumerate(raw_spans)
        ]
