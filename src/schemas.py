"""Pydantic v2 data schemas for TraceRAG benchmarks and execution traces."""

from pydantic import BaseModel, Field, model_validator


class CharSpan(BaseModel):
    """Half-open character interval [start_char, end_char) within a document."""

    doc_id: str
    start_char: int = Field(ge=0)
    end_char: int = Field(ge=0)

    @model_validator(mode="after")
    def _validate_bounds(self) -> "CharSpan":
        if self.end_char < self.start_char:
            raise ValueError(
                f"end_char ({self.end_char}) must be >= start_char ({self.start_char})"
            )
        return self

    @property
    def length(self) -> int:
        """Return the number of characters covered by this span."""
        return self.end_char - self.start_char


class BenchmarkQuery(BaseModel):
    """Benchmark evaluation query with answerability label and gold evidence spans."""

    query_id: str
    question: str
    answer: str
    is_answerable: bool
    gold_spans: list[CharSpan] = Field(default_factory=list)


class TraceRecord(BaseModel):
    """Per-query execution trace capturing retrieval spans, outcomes, and stage latencies."""

    query_id: str = ""
    candidate_pool_spans: list[CharSpan] = Field(default_factory=list)
    packed_context_spans: list[CharSpan] = Field(default_factory=list)
    oracle_correct: bool
    rag_correct: bool
    rag_abstained: bool = False
    model_answer: str = ""
    judge_method: str = ""
    t_embed_ms: float = Field(default=0.0, ge=0.0)
    t_search_ms: float = Field(default=0.0, ge=0.0)
    t_rerank_ms: float = Field(default=0.0, ge=0.0)
    t_generate_ms: float = Field(default=0.0, ge=0.0)
