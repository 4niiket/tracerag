"""Deterministic token-budget context packing."""

from collections.abc import Mapping, Sequence
from functools import lru_cache
from typing import Any, TypeVar

import tiktoken

T = TypeVar("T")


@lru_cache(maxsize=16)
def _get_encoding(tokenizer_name: str) -> tiktoken.Encoding:
    """Load a tiktoken encoding by encoding name or model name."""
    try:
        return tiktoken.get_encoding(tokenizer_name)
    except ValueError:
        return tiktoken.encoding_for_model(tokenizer_name)


def _extract_text(chunk: Any) -> str:
    """Extract text content from a string, mapping with 'text', or object with '.text'."""
    if isinstance(chunk, str):
        return chunk
    if isinstance(chunk, Mapping) and "text" in chunk:
        text = chunk["text"]
        if isinstance(text, str):
            return text
    if hasattr(chunk, "text") and isinstance(chunk.text, str):
        return chunk.text
    raise TypeError(
        "Chunk must be a str, mapping with str 'text', or object with str '.text'; "
        f"got {type(chunk)}"
    )


def pack_to_token_budget(
    chunks: Sequence[T],
    max_tokens: int = 2048,
    tokenizer_name: str = "cl100k_base",
) -> list[T]:
    """Greedily pack ranked chunks into a token budget, stopping on the first overflow.

    Iterates through ``chunks`` in rank order and appends each chunk while the
    cumulative token count stays within ``max_tokens``. Stops immediately at the
    first chunk whose addition would exceed ``max_tokens`` so rank ordering is
    strictly preserved.
    """
    if max_tokens < 0:
        raise ValueError(f"max_tokens must be non-negative, got {max_tokens}")
    if max_tokens == 0 or not chunks:
        return []

    encoding = _get_encoding(tokenizer_name)
    packed: list[T] = []
    used_tokens = 0

    for chunk in chunks:
        text = _extract_text(chunk)
        chunk_tokens = len(encoding.encode(text, disallowed_special=()))
        if used_tokens + chunk_tokens > max_tokens:
            break
        packed.append(chunk)
        used_tokens += chunk_tokens

    return packed
