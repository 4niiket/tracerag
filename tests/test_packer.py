"""Unit tests for deterministic token-budget context packing."""

from dataclasses import dataclass

import pytest
import tiktoken
from src.retrieval.packer import pack_to_token_budget


@dataclass
class DummyChunk:
    chunk_id: str
    text: str


def _token_len(text: str, encoding_name: str = "cl100k_base") -> int:
    enc = tiktoken.get_encoding(encoding_name)
    return len(enc.encode(text, disallowed_special=()))


class TestPackToTokenBudget:
    def test_exact_token_boundary_fit_and_overflow(self) -> None:
        c1 = "alpha beta gamma"
        c2 = "delta epsilon"
        c3 = "zeta"
        t1 = _token_len(c1)
        t2 = _token_len(c2)
        t3 = _token_len(c3)

        # Exact fit for c1 + c2
        exact_budget = t1 + t2
        assert pack_to_token_budget([c1, c2, c3], max_tokens=exact_budget) == [c1, c2]

        # 1 token short of fitting c2 -> stops before c2
        one_short = t1 + t2 - 1
        assert pack_to_token_budget([c1, c2, c3], max_tokens=one_short) == [c1]

        # Exact fit for all three
        assert pack_to_token_budget([c1, c2, c3], max_tokens=t1 + t2 + t3) == [c1, c2, c3]

    def test_stops_at_first_overflowing_chunk_without_skipping(self) -> None:
        small_first = "one"
        huge_middle = "word " * 50
        tiny_later = "two"

        budget = _token_len(small_first) + _token_len(tiny_later) + 5
        assert _token_len(huge_middle) > budget

        packed = pack_to_token_budget(
            [small_first, huge_middle, tiny_later],
            max_tokens=budget,
        )
        # Must stop at huge_middle and NOT include tiny_later
        assert packed == [small_first]

    def test_first_chunk_exceeds_budget_returns_empty(self) -> None:
        chunk = "this chunk is definitely longer than two tokens"
        assert pack_to_token_budget([chunk, "hi"], max_tokens=2) == []

    def test_supports_objects_and_dicts_and_is_deterministic(self) -> None:
        chunks_obj = [
            DummyChunk("1", "hello world"),
            DummyChunk("2", "foo bar baz"),
            DummyChunk("3", "extra text " * 20),
        ]
        budget = _token_len(chunks_obj[0].text) + _token_len(chunks_obj[1].text)
        run1 = pack_to_token_budget(chunks_obj, max_tokens=budget)
        run2 = pack_to_token_budget(chunks_obj, max_tokens=budget)
        assert run1 == chunks_obj[:2]
        assert run1 == run2

        chunks_dict = [{"id": c.chunk_id, "text": c.text} for c in chunks_obj]
        assert pack_to_token_budget(chunks_dict, max_tokens=budget) == chunks_dict[:2]

    def test_model_name_tokenizer_and_special_tokens(self) -> None:
        chunks = ["<|endoftext|> special token test", "second chunk"]
        budget = _token_len(chunks[0], "o200k_base")
        packed = pack_to_token_budget(chunks, max_tokens=budget, tokenizer_name="gpt-4o")
        assert packed == [chunks[0]]

    def test_edge_cases(self) -> None:
        assert pack_to_token_budget([], max_tokens=100) == []
        assert pack_to_token_budget(["hello"], max_tokens=0) == []
        with pytest.raises(ValueError):
            pack_to_token_budget(["hello"], max_tokens=-1)
        with pytest.raises(TypeError):
            pack_to_token_budget([123], max_tokens=10)  # type: ignore[list-item]
