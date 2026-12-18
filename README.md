# TraceRAG

**Stage-resolved failure attribution and latency–accuracy evaluation for Retrieval-Augmented Generation over SEC filings.**

TraceRAG replaces coarse chunk-ID hit rates and opaque end-to-end accuracy numbers with **exact character-span provenance** `(doc_id, start_char, end_char)`, a **2,048-token budget-normalized packer**, an **Oracle-context capability gate**, and a **mutually exclusive 6-outcome decision tree** across a **180-query** FinanceBench-derived benchmark pooled over **84 SEC filings**.

---

## Executive Summary & Key Findings

1. **Structure-aware dense retrieval dominates the Pareto frontier (`17.6 ms` P50, `19.3%` answerable accuracy):**
   Across all 8 configurations (`{fixed, structure} × {dense, hybrid} × {no_rerank, rerank}`), `structure_dense_no_rerank` achieved the highest Packed Recall@2048 (**0.2216**), highest answerable RAG accuracy (**19.3%**, **32.8%** overall), and tied for lowest P50 retrieval latency (**17.64 ms**). Adding `BAAI/bge-reranker-base` increased P50 retrieval+rerank latency by two orders of magnitude (**1,915–2,842 ms**) with mixed end-to-end accuracy deltas (**−0.7 pp to +2.7 pp**).
2. **Oracle gating exposes generator over-abstention as the largest single bottleneck (`35.8%` of all traces):**
   Evaluating local `gemma3:12b` (`temperature=0.0`) on `gold_spans` alone yielded **54.7% (82/150)** answerable accuracy with **48 false abstentions** (while achieving **100.0% / 30/30** abstention on unanswerable queries). Consequently, **35.8% (515 / 1,440)** of sweep outcomes route to `GENERATION_CAPABILITY_FAILURE`—isolating model capability/prompt conservatism from retrieval defects.
3. **Cross-filing pooling exposes a sharp `Pool@30 → Packed@2048` compression drop:**
   Indexing all **84** filings (**19,772** fixed chunks / **31,714** structure chunks) into one shared search space without metadata pre-filtering yielded **0.3578–0.4099** Pool Recall@30, dropping to **0.1362–0.2216** after deterministic 2,048-token packing—explaining **22.8%** `RETRIEVAL_MISS` and **7.8%** `RERANKER_CUTOFF_DROP` at `threshold = 0.5`.

---

## Results & Visualizations

### 8-Configuration Sweep (1,000 Paired Bootstrap Resamples, `seed=42`)

| Config | Overall Acc (n=180) | Answerable Acc (n=150) | Abstention Acc (n=30) | Packed Recall@2048 | MRR (Packed) | Δ Ans Acc vs Baseline | Retr+Rerank P50 / P95 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `fixed_dense_no_rerank` | 29.4% [22.8, 36.1] | 16.0% [10.0, 22.0] | 96.7% [90.0, 100.0] | 0.1759 [0.1258, 0.2273] | 0.1100 [0.0711, 0.1589] | 0.0 pp (ref) | 17.52 / 30.97 |
| `fixed_dense_rerank` | 30.6% [24.4, 37.2] | 16.7% [11.3, 22.7] | 100.0% [100.0, 100.0] | 0.1922 [0.1371, 0.2543] | 0.1244 [0.0839, 0.1700] | +0.7 pp [-5.3, +6.7] | 1,974.09 / 2,024.19 |
| `fixed_hybrid_no_rerank` | 30.6% [23.9, 37.2] | 16.7% [11.3, 22.7] | 100.0% [100.0, 100.0] | 0.1362 [0.0871, 0.1885] | 0.0833 [0.0478, 0.1222] | +0.7 pp [-4.7, +6.0] | 85.06 / 203.73 |
| `fixed_hybrid_rerank` | 31.1% [24.4, 37.8] | 17.3% [11.3, 23.3] | 100.0% [100.0, 100.0] | 0.2027 [0.1479, 0.2672] | **0.1456** [0.1000, 0.1978] | +1.3 pp [-4.7, +7.3] | 1,932.25 / 2,018.07 |
| `structure_dense_no_rerank` | **32.8%** [26.1, 39.4] | **19.3%** [12.7, 26.0] | 100.0% [100.0, 100.0] | **0.2216** [0.1633, 0.2806] | 0.1217 [0.0805, 0.1701] | **+3.3 pp** [-2.0, +9.3] | **17.64 / 30.48** |
| `structure_dense_rerank` | 32.2% [25.6, 38.9] | 18.7% [13.3, 25.3] | 100.0% [100.0, 100.0] | 0.1852 [0.1303, 0.2463] | 0.1078 [0.0661, 0.1517] | +2.7 pp [-4.0, +9.3] | 1,915.44 / 1,937.70 |
| `structure_hybrid_no_rerank` | 29.4% [23.3, 35.6] | 15.3% [10.0, 21.3] | 100.0% [100.0, 100.0] | 0.1383 [0.0885, 0.1901] | 0.0947 [0.0527, 0.1347] | -0.7 pp [-6.0, +4.0] | 113.63 / 291.88 |
| `structure_hybrid_rerank` | 31.7% [25.6, 38.9] | 18.0% [12.0, 24.0] | 100.0% [100.0, 100.0] | 0.2044 [0.1452, 0.2673] | 0.1224 [0.0785, 0.1699] | +2.0 pp [-5.3, +8.7] | 2,841.71 / 3,090.82 |

> **Statistical Power Note:** With `n = 150` answerable queries (`n = 180` overall), unpaired 95% confidence intervals span roughly **±6–7 pp**, and pairwise accuracy differences across configs fall inside overlapping CIs (`Δ Acc` up to `+3.3 pp [-2.0, +9.3]`). On the `n = 30` unanswerable negative slice, each single query shifts abstention accuracy by **3.3 pp**, producing wide binomial CIs when errors occur (`[90.0%, 100.0%]` at 29/30). Full per-stage generation latencies (`37.6–41.0 s` P50 on local `gemma3:12b`) and JSON metrics are in [artifacts/final_results_table.md](artifacts/final_results_table.md) and [artifacts/final_metrics.json](artifacts/final_metrics.json).

### Pareto Frontier & Failure Taxonomy

![TraceRAG Latency-Accuracy Pareto Frontier](artifacts/figures/pareto_frontier.png)

![Mutually Exclusive 6-Outcome Failure Breakdown](artifacts/figures/failure_breakdown.png)

---

## Methodology

### 1. Character-Span Ground Truth & Benchmark Construction
- **Corpus (`84` SEC filings, `32` companies):** Downloaded and normalized all open-source `PatronusAI/financebench` filings into `data/parsed_docs/{doc_id}.txt` using PyMuPDF and NFKC/whitespace normalization ([src/ingestion/parse_pdfs.py](src/ingestion/parse_pdfs.py)).
- **Offset Alignment (`189` evidence passages):** Mapped each evidence passage to exact `[start_char, end_char)` spans via whitespace-normalized exact matching (68 passages) and anchor-guided `rapidfuzz.fuzz.partial_ratio_alignment` fallback (121 passages), achieving **99.12% mean similarity** (min **90.89%**; [artifacts/offset_audit.md](artifacts/offset_audit.md)).
- **Negative Controls (`30` unanswerables):** Combined the 150 answerable queries with 30 cross-company unanswerables (`15` zero-mention out-of-corpus peer comparisons + `15` strictly post-filing-period comparisons) verified to have zero comparative prior-year leakage in [data/benchmark_v1.jsonl](data/benchmark_v1.jsonl) ([src/ingestion/build_benchmark.py](src/ingestion/build_benchmark.py)).
- **Interval-Merged Span Metrics:** `span_recall` merges overlapping/adjacent intervals per `doc_id` before intersecting gold and retrieved spans so overlapping chunks never double-count ([src/evaluation/metrics.py](src/evaluation/metrics.py)).

### 2. Pooled Retrieval & Budget-Normalized Context Packing
- **Dual Chunkers ([src/retrieval/chunkers.py](src/retrieval/chunkers.py)):**
  - `FixedTokenChunker(chunk_size=512, overlap=64)` using `cl100k_base` UTF-8 byte-to-char boundary mapping (**19,772** chunks).
  - `StructureAwareChunker(max_tokens=512)` preserving section headers and atomic Markdown/ASCII tables (splitting oversized tables strictly on row boundaries; **31,714** chunks).
  - Every chunk satisfies `doc_text[chunk.start_char:chunk.end_char] == chunk.text`.
- **Single Pooled Index ([src/retrieval/index.py](src/retrieval/index.py)):** All chunks across all 84 filings share one search space (`BAAI/bge-base-en-v1.5` normalized cosine similarity, financial-aware `BM25Okapi`, and Reciprocal Rank Fusion with `rrf_k=60` over top-60 dense + top-60 BM25 → top-30 pool).
- **Cross-Encoder Reranker ([src/retrieval/reranker.py](src/retrieval/reranker.py)):** `BAAI/bge-reranker-base` rescoring `(query, chunk.text)` pairs for the top-30 candidate pool.
- **Greedy 2,048-Token Packing ([src/retrieval/packer.py](src/retrieval/packer.py)):** `pack_to_token_budget(..., max_tokens=2048)` inserts ranked chunks deterministically and stops at the first overflowing chunk.

### 3. Mutually Exclusive 6-Outcome Attribution & Judge Calibration
Every execution trace (`TraceRecord`) is routed through a strict decision tree ([src/evaluation/classifier.py](src/evaluation/classifier.py)):

1. `not is_answerable` → `PASS` if `rag_abstained` else `ABSTENTION_FAILURE`
2. `rag_correct` → `PASS`
3. `not oracle_correct` → `GENERATION_CAPABILITY_FAILURE`
4. `pool_recall < threshold` → `RETRIEVAL_MISS`
5. `packed_recall < threshold` → `RERANKER_CUTOFF_DROP`
6. Otherwise → `RESIDUAL_GROUNDED_FAILURE`

- **Cross-Family Judge Validation ([artifacts/judge_calibration_report.md](artifacts/judge_calibration_report.md)):** Stratified 100-trace calibration (`50 dev` / `50 test`) comparing the Gemini judge against blind labels: **`dev` $\kappa = 0.9587$** (98.0% acc), **held-out `test` $\kappa = 0.8780$** (94.0% acc), **overall $\kappa = 0.9180$** (96.0% acc, `TP=56, FP=4, FN=0, TN=40`).
- **Threshold Sensitivity ([artifacts/threshold_sensitivity.md](artifacts/threshold_sensitivity.md)):** Evaluated `recall_threshold` across `0.3`, `0.5`, and `0.7` over all 1,440 traces; `RESIDUAL_GROUNDED_FAILURE` shifts smoothly from `50 (3.5%)` → `36 (2.5%)` → `25 (1.7%)`, confirming bucket stability around `0.5`.

---

## Limitations & Next Steps

- **Conservative abstention on local 12B (`gemma3:12b`):** The strict anti-hallucination prompt caused 48/150 false abstentions even on Oracle `gold_spans`. Next step: test calibrated abstention prompts or larger/reasoning-tuned models to separate prompt conservatism from true capacity limits.
- **Offset Alignment Artifacts (`10` passages `< 95%` similarity):** Listed in [artifacts/offset_audit.md](artifacts/offset_audit.md) (minimum `90.89%`), driven by concatenated tokens (`Costofgoodssold`, `Cashandcashequivalents`) in FinanceBench's source evidence strings vs. clean spacing from PyMuPDF.
- **Residual Grounded Failures (`36` total at `threshold=0.5`, `25` exported):** Inspected in [artifacts/residual_audit_sample.md](artifacts/residual_audit_sample.md); failures cluster around distractor chunks from other fiscal years/companies and table formatting splits—motivating filing-metadata routing and structured table serialization in future iterations.

---

## Quickstart

### Local Environment & Unit Tests
```bash
python3 -m pip install -e .
ruff check src tests
pytest -q
```

### Reproduce Statistical Tables, Figures & Sensitivity Reports
*(Works offline directly from cached `artifacts/runs/*.jsonl` and `data/benchmark_v1.jsonl`—no GPU or API keys needed.)*
```bash
python3 -m src.evaluation.bootstrap
python3 -m src.evaluation.plots
python3 -m src.evaluation.sensitivity
python3 -m src.evaluation.judge_calibration --score
```

### Re-Run Retrieval / Generation Pipeline
Copy `.env.example` to `.env` with your Ollama generator and judge API credentials, then:
```bash
python3 -m src.runner --retrieval-only   # timed pooled retrieval + packing sweep
python3 -m src.evaluation.oracle         # Oracle gold-span baseline
python3 -m src.runner                    # generation + cross-family judge (resumable)
```

### Docker
```bash
docker compose run --rm test
docker compose run --rm report
```
