"""8-configuration retrieval + generation sweep runner for TraceRAG."""

from __future__ import annotations

import argparse
import json
import logging
from dataclasses import dataclass
from pathlib import Path
from statistics import median
from typing import Literal

import numpy as np
import torch

from src.evaluation.metrics import span_mrr, span_recall
from src.evaluation.oracle import (
    BENCHMARK_PATH,
    ORACLE_OUTPUT_PATH,
    GeneratorFn,
    build_oracle_prompts,
    judge_rag_output,
    load_benchmark,
    make_generator,
    resolve_generator_config,
    resolve_judge_config,
)
from src.ingestion.parse_pdfs import PARSED_DOC_DIR
from src.retrieval.chunkers import Chunk, FixedTokenChunker, StructureAwareChunker
from src.retrieval.index import DEFAULT_EMBED_MODEL, PooledHybridIndex, ScoredChunk, SearchMode
from src.retrieval.packer import pack_to_token_budget
from src.retrieval.reranker import DEFAULT_RERANKER_MODEL, CrossEncoderReranker
from src.schemas import BenchmarkQuery, TraceRecord

logger = logging.getLogger(__name__)

RUNS_DIR = Path("artifacts/runs")
INDEX_CACHE_DIR = Path("artifacts/index_cache")
WEEK2_SUMMARY_PATH = Path("artifacts/week2_retrieval_summary.md")

ChunkerKind = Literal["fixed", "structure"]


@dataclass(frozen=True)
class SweepConfig:
    """Single point in the 8-configuration retrieval sweep."""

    chunker: ChunkerKind
    mode: SearchMode
    rerank: bool

    @property
    def name(self) -> str:
        rerank_tag = "rerank" if self.rerank else "no_rerank"
        return f"{self.chunker}_{self.mode}_{rerank_tag}"


SWEEP_CONFIGS: tuple[SweepConfig, ...] = (
    SweepConfig("fixed", "dense", False),
    SweepConfig("fixed", "dense", True),
    SweepConfig("fixed", "hybrid", False),
    SweepConfig("fixed", "hybrid", True),
    SweepConfig("structure", "dense", False),
    SweepConfig("structure", "dense", True),
    SweepConfig("structure", "hybrid", False),
    SweepConfig("structure", "hybrid", True),
)


def _auto_device() -> str:
    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def _load_parsed_corpus(parsed_dir: Path = PARSED_DOC_DIR) -> dict[str, str]:
    files = sorted(parsed_dir.glob("*.txt"))
    if not files:
        raise FileNotFoundError(f"No parsed documents found in {parsed_dir}")
    return {p.stem: p.read_text(encoding="utf-8") for p in files}


def _build_or_load_index(
    chunker_kind: ChunkerKind,
    corpus: dict[str, str],
    *,
    cache_dir: Path = INDEX_CACHE_DIR,
    embed_model: str = DEFAULT_EMBED_MODEL,
    device: str | None = None,
) -> PooledHybridIndex:
    cache_dir.mkdir(parents=True, exist_ok=True)
    chunks_path = cache_dir / f"{chunker_kind}_chunks.jsonl"
    emb_path = cache_dir / f"{chunker_kind}_embeddings.npz"

    if chunks_path.exists():
        chunks = [
            Chunk.model_validate_json(line)
            for line in chunks_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        logger.info("Loaded %d cached %s chunks", len(chunks), chunker_kind)
    else:
        chunker = (
            FixedTokenChunker(chunk_size=512, overlap=64)
            if chunker_kind == "fixed"
            else StructureAwareChunker(max_tokens=512)
        )
        chunks = []
        for doc_id, text in corpus.items():
            chunks.extend(chunker.chunk_document(doc_id, text))
        with chunks_path.open("w", encoding="utf-8") as f:
            for c in chunks:
                f.write(c.model_dump_json() + "\n")
        logger.info("Built and cached %d %s chunks", len(chunks), chunker_kind)

    embeddings: np.ndarray | None = None
    if emb_path.exists():
        loaded = PooledHybridIndex.load_embeddings(emb_path)
        if loaded.shape[0] == len(chunks):
            embeddings = loaded
            logger.info("Loaded cached %s embeddings (%s)", chunker_kind, embeddings.shape)

    index = PooledHybridIndex(
        chunks,
        model_name=embed_model,
        embeddings=embeddings,
        device=device,
        show_progress_bar=True,
    )
    if embeddings is None:
        index.save_embeddings(emb_path)
        logger.info("Saved %s embeddings to %s", chunker_kind, emb_path)
    return index


def _load_oracle_map(oracle_path: Path = ORACLE_OUTPUT_PATH) -> dict[str, bool]:
    if not oracle_path.exists():
        return {}
    mapping: dict[str, bool] = {}
    with oracle_path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rec = json.loads(line)
                mapping[rec["query_id"]] = bool(rec["oracle_correct"])
    return mapping


def _format_rag_context(packed_chunks: list[Chunk]) -> str:
    blocks = []
    for idx, ch in enumerate(packed_chunks, start=1):
        blocks.append(
            f"[Chunk {idx} | {ch.doc_id} chars {ch.start_char}-{ch.end_char}]\n{ch.text}"
        )
    return "\n\n".join(blocks)


def _format_rag_context_from_spans(
    packed_spans: list,
    parsed_dir: Path,
    doc_cache: dict[str, str],
) -> str:
    blocks = []
    for idx, sp in enumerate(packed_spans, start=1):
        if sp.doc_id not in doc_cache:
            doc_path = parsed_dir / f"{sp.doc_id}.txt"
            if not doc_path.exists():
                raise FileNotFoundError(f"Missing parsed document for {sp.doc_id}: {doc_path}")
            doc_cache[sp.doc_id] = doc_path.read_text(encoding="utf-8")
        text = doc_cache[sp.doc_id][sp.start_char : sp.end_char]
        blocks.append(f"[Chunk {idx} | {sp.doc_id} chars {sp.start_char}-{sp.end_char}]\n{text}")
    return "\n\n".join(blocks)


def _load_traces(path: Path) -> list[TraceRecord]:
    traces: list[TraceRecord] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                traces.append(TraceRecord.model_validate_json(line))
    return traces


def _write_traces_atomic(path: Path, traces: list[TraceRecord]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".jsonl.tmp")
    with tmp_path.open("w", encoding="utf-8") as f:
        for trace in traces:
            f.write(trace.model_dump_json() + "\n")
    tmp_path.replace(path)


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    return float(np.percentile(np.asarray(values, dtype=np.float64), pct))


def _summarize_traces(
    cfg: SweepConfig,
    queries: list[BenchmarkQuery],
    traces: list[TraceRecord],
    *,
    out_path: Path,
    all_embed_ms: list[float] | None = None,
    all_search_ms: list[float] | None = None,
    all_rerank_ms: list[float] | None = None,
    all_total_ms: list[float] | None = None,
    ranked_spans_per_query: list[list] | None = None,
    mean_packed_tokens: float = 0.0,
) -> dict:
    pool_recalls: list[float] = []
    packed_recalls: list[float] = []
    pool_mrrs: list[float] = []
    packed_mrrs: list[float] = []
    gen_ms: list[float] = []
    ans_correct = 0
    ans_total = 0

    trace_by_qid = {t.query_id: t for t in traces}
    embed_vals = all_embed_ms if all_embed_ms is not None else [t.t_embed_ms for t in traces]
    search_vals = all_search_ms if all_search_ms is not None else [t.t_search_ms for t in traces]
    rerank_vals = all_rerank_ms if all_rerank_ms is not None else [t.t_rerank_ms for t in traces]
    total_vals = (
        all_total_ms
        if all_total_ms is not None
        else [t.t_embed_ms + t.t_search_ms + t.t_rerank_ms for t in traces]
    )

    for q_idx, q in enumerate(queries):
        tr = trace_by_qid[q.query_id]
        gen_ms.append(tr.t_generate_ms)
        if q.is_answerable:
            ans_total += 1
            if tr.rag_correct:
                ans_correct += 1
            pool_recalls.append(span_recall(q.gold_spans, tr.candidate_pool_spans))
            packed_recalls.append(span_recall(q.gold_spans, tr.packed_context_spans))
            ranked_sp = (
                ranked_spans_per_query[q_idx]
                if ranked_spans_per_query is not None
                else tr.candidate_pool_spans
            )
            pool_mrrs.append(span_mrr(q.gold_spans, ranked_sp, threshold=0.5))
            packed_mrrs.append(span_mrr(q.gold_spans, tr.packed_context_spans, threshold=0.5))

    return {
        "config": cfg.name,
        "chunker": cfg.chunker,
        "mode": cfg.mode,
        "rerank": cfg.rerank,
        "pool_recall": float(np.mean(pool_recalls)) if pool_recalls else 0.0,
        "packed_recall": float(np.mean(packed_recalls)) if packed_recalls else 0.0,
        "pool_mrr": float(np.mean(pool_mrrs)) if pool_mrrs else 0.0,
        "packed_mrr": float(np.mean(packed_mrrs)) if packed_mrrs else 0.0,
        "rag_accuracy": (ans_correct / ans_total) if ans_total else 0.0,
        "mean_packed_tokens": mean_packed_tokens,
        "p50_embed_ms": _percentile(embed_vals, 50),
        "p50_search_ms": _percentile(search_vals, 50),
        "p50_rerank_ms": _percentile(rerank_vals, 50),
        "p50_total_ms": _percentile(total_vals, 50),
        "p95_total_ms": _percentile(total_vals, 95),
        "p50_generate_ms": _percentile(gen_ms, 50),
        "runs_file": str(out_path),
    }


def evaluate_cached_generation(
    cfg: SweepConfig,
    queries: list[BenchmarkQuery],
    *,
    generator: GeneratorFn,
    judge_fn: GeneratorFn | None,
    oracle_map: dict[str, bool] | None = None,
    runs_dir: Path = RUNS_DIR,
    parsed_dir: Path = PARSED_DOC_DIR,
    force: bool = False,
) -> dict:
    """Reuse Week 2 retrieval spans/timings from ``runs_dir`` and run generation + judge."""
    out_path = runs_dir / f"{cfg.name}.jsonl"
    ckpt_path = runs_dir / f"{cfg.name}.ckpt.jsonl"
    if not out_path.exists():
        raise FileNotFoundError(f"Cached retrieval traces missing: {out_path}")

    cached_traces = _load_traces(out_path)
    cached_by_qid = {t.query_id: t for t in cached_traces}
    if len(cached_by_qid) != len(queries):
        raise ValueError(
            f"Cached trace count ({len(cached_by_qid)}) != queries ({len(queries)}) in {out_path}"
        )

    completed_by_qid: dict[str, TraceRecord] = {}
    if not force:
        for tr in cached_traces:
            if tr.judge_method:
                completed_by_qid[tr.query_id] = tr
        if ckpt_path.exists():
            for tr in _load_traces(ckpt_path):
                if tr.judge_method:
                    completed_by_qid[tr.query_id] = tr

    if len(completed_by_qid) == len(queries) and not force:
        logger.info("Skipping %s (all %d queries already evaluated)", cfg.name, len(queries))
        ordered = [completed_by_qid[q.query_id] for q in queries]
        return _summarize_traces(cfg, queries, ordered, out_path=out_path)

    if completed_by_qid:
        logger.info(
            "Resuming %s generation: %d/%d queries already checkpointed",
            cfg.name,
            len(completed_by_qid),
            len(queries),
        )

    doc_cache: dict[str, str] = {}
    oracle_lookup = oracle_map or {}
    final_by_qid: dict[str, TraceRecord] = dict(completed_by_qid)

    ckpt_mode = "a" if (ckpt_path.exists() and not force) else "w"
    with ckpt_path.open(ckpt_mode, encoding="utf-8") as ckpt_f:
        for idx, q in enumerate(queries, start=1):
            if q.query_id in final_by_qid:
                continue
            base_tr = cached_by_qid[q.query_id]
            ctx = _format_rag_context_from_spans(
                base_tr.packed_context_spans, parsed_dir=parsed_dir, doc_cache=doc_cache
            )
            sys_prompt, user_prompt = build_oracle_prompts(q.question, ctx)
            pred, t_gen_ms = generator(sys_prompt, user_prompt)
            rag_abstained, rag_correct, judge_method = judge_rag_output(
                q, pred, judge_fn=judge_fn
            )
            updated = base_tr.model_copy(
                update={
                    "oracle_correct": oracle_lookup.get(q.query_id, base_tr.oracle_correct),
                    "rag_correct": rag_correct,
                    "rag_abstained": rag_abstained,
                    "model_answer": pred,
                    "judge_method": judge_method,
                    "t_generate_ms": round(t_gen_ms, 3),
                }
            )
            ckpt_f.write(updated.model_dump_json() + "\n")
            ckpt_f.flush()
            final_by_qid[q.query_id] = updated

            if idx % 30 == 0 or idx == len(queries):
                logger.info("  %s generation: %d/%d queries", cfg.name, idx, len(queries))

    ordered_traces = [final_by_qid[q.query_id] for q in queries]
    _write_traces_atomic(out_path, ordered_traces)
    ckpt_path.unlink(missing_ok=True)
    return _summarize_traces(cfg, queries, ordered_traces, out_path=out_path)


def evaluate_config(
    cfg: SweepConfig,
    queries: list[BenchmarkQuery],
    index: PooledHybridIndex,
    reranker: CrossEncoderReranker | None,
    *,
    top_k: int = 30,
    max_tokens: int = 2048,
    warmup_queries: int = 10,
    timed_passes: int = 3,
    retrieval_only: bool = True,
    generator: GeneratorFn | None = None,
    judge_fn: GeneratorFn | None = None,
    oracle_map: dict[str, bool] | None = None,
    runs_dir: Path = RUNS_DIR,
    force: bool = False,
) -> dict:
    """Run warm-up + 3 timed retrieval/rerank passes and optional generation for one config."""
    if cfg.rerank and reranker is None:
        raise ValueError(f"Reranker instance required for {cfg.name}")
    if not retrieval_only and generator is None:
        raise ValueError(f"Generator callable required when retrieval_only=False ({cfg.name})")

    # 1. Warm-up pass (discarded from timing)
    n_warm = min(warmup_queries, len(queries))
    for q in queries[:n_warm]:
        resp = index.search(q.question, mode=cfg.mode, top_k=top_k)
        if cfg.rerank and reranker is not None:
            reranker.rerank(q.question, resp.results)

    # 2. Timed retrieval (+ optional reranking) passes
    per_query_embed: list[list[float]] = [[] for _ in queries]
    per_query_search: list[list[float]] = [[] for _ in queries]
    per_query_rerank: list[list[float]] = [[] for _ in queries]
    all_embed_ms: list[float] = []
    all_search_ms: list[float] = []
    all_rerank_ms: list[float] = []
    all_total_ms: list[float] = []

    final_pools: list[list[ScoredChunk]] = [[] for _ in queries]
    final_ranked: list[list[ScoredChunk]] = [[] for _ in queries]

    for pass_idx in range(timed_passes):
        for q_idx, q in enumerate(queries):
            resp = index.search(q.question, mode=cfg.mode, top_k=top_k)
            t_embed = resp.t_embed_ms
            t_search = resp.t_search_ms

            if cfg.rerank and reranker is not None:
                ranked_results, t_rerank = reranker.rerank(q.question, resp.results)
            else:
                ranked_results = resp.results
                t_rerank = 0.0

            per_query_embed[q_idx].append(t_embed)
            per_query_search[q_idx].append(t_search)
            per_query_rerank[q_idx].append(t_rerank)
            all_embed_ms.append(t_embed)
            all_search_ms.append(t_search)
            all_rerank_ms.append(t_rerank)
            all_total_ms.append(t_embed + t_search + t_rerank)

            if pass_idx == 0:
                final_pools[q_idx] = resp.results
                final_ranked[q_idx] = ranked_results

            if (q_idx + 1) % 60 == 0 or (q_idx + 1) == len(queries):
                logger.info(
                    "  %s pass %d/%d: %d/%d queries",
                    cfg.name,
                    pass_idx + 1,
                    timed_passes,
                    q_idx + 1,
                    len(queries),
                )

    # 3. Deterministic 2,048-token packing + optional single-pass generation with checkpointing
    runs_dir.mkdir(parents=True, exist_ok=True)
    out_path = runs_dir / f"{cfg.name}.jsonl"
    ckpt_path = runs_dir / f"{cfg.name}.ckpt.jsonl"
    oracle_lookup = oracle_map or {}

    completed_by_qid: dict[str, TraceRecord] = {}
    if not retrieval_only and not force and ckpt_path.exists():
        for tr in _load_traces(ckpt_path):
            if tr.judge_method:
                completed_by_qid[tr.query_id] = tr

    packed_token_counts: list[int] = []
    ranked_spans_per_query: list[list] = []
    traces_out: list[TraceRecord] = []

    ckpt_f = (
        ckpt_path.open("a" if (ckpt_path.exists() and not force) else "w", encoding="utf-8")
        if not retrieval_only
        else None
    )
    try:
        for q_idx, q in enumerate(queries):
            pool_chunks = [sc.chunk for sc in final_pools[q_idx]]
            ranked_chunks = [sc.chunk for sc in final_ranked[q_idx]]
            packed_chunks = pack_to_token_budget(ranked_chunks, max_tokens=max_tokens)

            pool_spans = [c.to_char_span() for c in pool_chunks]
            ranked_spans = [c.to_char_span() for c in ranked_chunks]
            packed_spans = [c.to_char_span() for c in packed_chunks]
            ranked_spans_per_query.append(ranked_spans)
            packed_token_counts.append(sum(c.token_count for c in packed_chunks))

            if retrieval_only:
                trace = TraceRecord(
                    query_id=q.query_id,
                    candidate_pool_spans=pool_spans,
                    packed_context_spans=packed_spans,
                    oracle_correct=oracle_lookup.get(q.query_id, False),
                    rag_correct=False,
                    rag_abstained=False,
                    t_embed_ms=round(median(per_query_embed[q_idx]), 3),
                    t_search_ms=round(median(per_query_search[q_idx]), 3),
                    t_rerank_ms=round(median(per_query_rerank[q_idx]), 3),
                    t_generate_ms=0.0,
                )
            elif q.query_id in completed_by_qid:
                trace = completed_by_qid[q.query_id]
            else:
                assert generator is not None
                ctx = _format_rag_context(packed_chunks)
                sys_prompt, user_prompt = build_oracle_prompts(q.question, ctx)
                pred, t_gen_ms = generator(sys_prompt, user_prompt)
                rag_abstained, rag_correct, judge_method = judge_rag_output(
                    q, pred, judge_fn=judge_fn
                )
                trace = TraceRecord(
                    query_id=q.query_id,
                    candidate_pool_spans=pool_spans,
                    packed_context_spans=packed_spans,
                    oracle_correct=oracle_lookup.get(q.query_id, False),
                    rag_correct=rag_correct,
                    rag_abstained=rag_abstained,
                    model_answer=pred,
                    judge_method=judge_method,
                    t_embed_ms=round(median(per_query_embed[q_idx]), 3),
                    t_search_ms=round(median(per_query_search[q_idx]), 3),
                    t_rerank_ms=round(median(per_query_rerank[q_idx]), 3),
                    t_generate_ms=round(t_gen_ms, 3),
                )
                if ckpt_f is not None:
                    ckpt_f.write(trace.model_dump_json() + "\n")
                    ckpt_f.flush()
            traces_out.append(trace)
    finally:
        if ckpt_f is not None:
            ckpt_f.close()

    _write_traces_atomic(out_path, traces_out)
    if ckpt_path.exists():
        ckpt_path.unlink(missing_ok=True)

    return _summarize_traces(
        cfg,
        queries,
        traces_out,
        out_path=out_path,
        all_embed_ms=all_embed_ms,
        all_search_ms=all_search_ms,
        all_rerank_ms=all_rerank_ms,
        all_total_ms=all_total_ms,
        ranked_spans_per_query=ranked_spans_per_query,
        mean_packed_tokens=float(np.mean(packed_token_counts)) if packed_token_counts else 0.0,
    )


def write_retrieval_summary(
    summaries: list[dict],
    output_path: Path = WEEK2_SUMMARY_PATH,
    *,
    num_queries: int,
    num_answerable: int,
    timed_passes: int,
    warmup_queries: int,
    max_tokens: int,
) -> None:
    """Write Markdown comparison table across all 8 sweep configurations."""
    lines = [
        "# Week 2 Retrieval Sweep Summary",
        "",
        f"- Benchmark queries: **{num_queries}** ({num_answerable} answerable)",
        f"- Token budget: **{max_tokens}** tokens (`pack_to_token_budget`)",
        f"- Timing protocol: **{warmup_queries}** warm-up queries discarded, "
        f"**{timed_passes}** timed retrieval+rerank passes across all queries",
        "",
        "| Config | Chunker | Mode | Rerank | Pool Recall@30 | Packed Recall@2048 | "
        "MRR (Ranked) | MRR (Packed) | P50 Embed (ms) | P50 Search (ms) | "
        "P50 Rerank (ms) | P50 Total (ms) | P95 Total (ms) |",
        "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | "
        "---: | ---: | ---: |",
    ]
    for s in summaries:
        rerank_str = "yes" if s["rerank"] else "no"
        lines.append(
            f"| `{s['config']}` | `{s['chunker']}` | `{s['mode']}` | {rerank_str} "
            f"| {s['pool_recall']:.4f} | {s['packed_recall']:.4f} "
            f"| {s['pool_mrr']:.4f} | {s['packed_mrr']:.4f} "
            f"| {s['p50_embed_ms']:.2f} | {s['p50_search_ms']:.2f} "
            f"| {s['p50_rerank_ms']:.2f} | {s['p50_total_ms']:.2f} | {s['p95_total_ms']:.2f} |"
        )
    lines.append("")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")


def run_sweep(
    *,
    benchmark_path: Path = BENCHMARK_PATH,
    parsed_dir: Path = PARSED_DOC_DIR,
    runs_dir: Path = RUNS_DIR,
    cache_dir: Path = INDEX_CACHE_DIR,
    summary_path: Path = WEEK2_SUMMARY_PATH,
    retrieval_only: bool = True,
    timed_passes: int = 3,
    warmup_queries: int = 10,
    top_k: int = 30,
    max_tokens: int = 2048,
    device: str | None = None,
    force: bool = False,
) -> list[dict]:
    """Run the 8-configuration sweep and write per-config JSONL traces + summary Markdown."""
    queries = load_benchmark(benchmark_path)
    oracle_map = _load_oracle_map()

    generator: GeneratorFn | None = None
    judge_fn: GeneratorFn | None = None
    if not retrieval_only:
        gen_cfg = resolve_generator_config()
        judge_cfg = resolve_judge_config(generator_config=gen_cfg)
        logger.info(
            "Generator: %s (%s) | Cross-family Judge: %s (%s)",
            gen_cfg.provider,
            gen_cfg.model,
            judge_cfg.provider,
            judge_cfg.model,
        )
        generator = make_generator(gen_cfg)
        judge_fn = make_generator(judge_cfg)

    needs_retrieval = retrieval_only or force or any(
        not (runs_dir / f"{cfg.name}.jsonl").exists() for cfg in SWEEP_CONFIGS
    )

    indices: dict[ChunkerKind, PooledHybridIndex] | None = None
    reranker: CrossEncoderReranker | None = None
    if needs_retrieval:
        chosen_device = device or _auto_device()
        logger.info("Using compute device: %s", chosen_device)
        corpus = _load_parsed_corpus(parsed_dir)
        indices = {
            "fixed": _build_or_load_index(
                "fixed", corpus, cache_dir=cache_dir, device=chosen_device
            ),
            "structure": _build_or_load_index(
                "structure", corpus, cache_dir=cache_dir, device=chosen_device
            ),
        }
        reranker = CrossEncoderReranker(model_name=DEFAULT_RERANKER_MODEL, device=chosen_device)

    summaries: list[dict] = []
    for cfg in SWEEP_CONFIGS:
        logger.info("Evaluating configuration: %s", cfg.name)
        out_path = runs_dir / f"{cfg.name}.jsonl"
        if not retrieval_only and out_path.exists() and not force:
            assert generator is not None
            summary = evaluate_cached_generation(
                cfg,
                queries,
                generator=generator,
                judge_fn=judge_fn,
                oracle_map=oracle_map,
                runs_dir=runs_dir,
                parsed_dir=parsed_dir,
                force=force,
            )
        else:
            assert indices is not None
            summary = evaluate_config(
                cfg,
                queries,
                indices[cfg.chunker],
                reranker if cfg.rerank else None,
                top_k=top_k,
                max_tokens=max_tokens,
                warmup_queries=warmup_queries,
                timed_passes=timed_passes,
                retrieval_only=retrieval_only,
                generator=generator,
                judge_fn=judge_fn,
                oracle_map=oracle_map,
                runs_dir=runs_dir,
                force=force,
            )
        summaries.append(summary)
        logger.info(
            "Done %s: packed_recall=%.4f, mrr=%.4f, rag_acc=%.4f, p50=%.2fms, p95=%.2fms",
            cfg.name,
            summary["packed_recall"],
            summary["packed_mrr"],
            summary["rag_accuracy"],
            summary["p50_total_ms"],
            summary["p95_total_ms"],
        )

    if retrieval_only:
        num_answerable = sum(1 for q in queries if q.is_answerable)
        write_retrieval_summary(
            summaries,
            output_path=summary_path,
            num_queries=len(queries),
            num_answerable=num_answerable,
            timed_passes=timed_passes,
            warmup_queries=warmup_queries,
            max_tokens=max_tokens,
        )
    return summaries


def main() -> None:
    parser = argparse.ArgumentParser(description="Run TraceRAG 8-configuration sweep.")
    parser.add_argument(
        "--retrieval-only",
        "--dry-run",
        dest="retrieval_only",
        action="store_true",
        help="Skip LLM generation and report retrieval metrics + latencies only.",
    )
    parser.add_argument("--passes", type=int, default=3, help="Number of timed retrieval passes.")
    parser.add_argument("--warmup", type=int, default=10, help="Warm-up query count per config.")
    parser.add_argument("--device", type=str, default=None, help="Override torch device.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-run retrieval and generation even if cached files or checkpoints exist.",
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    summaries = run_sweep(
        retrieval_only=args.retrieval_only,
        timed_passes=args.passes,
        warmup_queries=args.warmup,
        device=args.device,
        force=args.force,
    )
    print(f"Sweep complete ({len(summaries)} configs).")


if __name__ == "__main__":
    main()
