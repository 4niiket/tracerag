# Retrieval Recall Threshold Sensitivity Analysis

- Configurations evaluated: **8**
- Thresholds tested: **0.3, 0.5, 0.7**

## Aggregate Failure-Bucket Distribution Across All Configurations

| Threshold | Total | PASS | ABSTENTION_FAILURE | GENERATION_CAPABILITY_FAILURE | RETRIEVAL_MISS | RERANKER_CUTOFF_DROP | RESIDUAL_GROUNDED_FAILURE |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.3 | 1440 | 446 (31.0%) | 1 (0.1%) | 515 (35.8%) | 292 (20.3%) | 136 (9.4%) | 50 (3.5%) |
| 0.5 | 1440 | 446 (31.0%) | 1 (0.1%) | 515 (35.8%) | 329 (22.8%) | 113 (7.8%) | 36 (2.5%) |
| 0.7 | 1440 | 446 (31.0%) | 1 (0.1%) | 515 (35.8%) | 360 (25.0%) | 93 (6.5%) | 25 (1.7%) |

## Per-Configuration Breakdown

| Config | Threshold | PASS | ABSTENTION_FAILURE | GENERATION_CAPABILITY_FAILURE | RETRIEVAL_MISS | RERANKER_CUTOFF_DROP | RESIDUAL_GROUNDED_FAILURE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `fixed_dense_no_rerank` | 0.3 | 53 (29.4%) | 1 (0.6%) | 66 (36.7%) | 37 (20.6%) | 15 (8.3%) | 8 (4.4%) |
| `fixed_dense_no_rerank` | 0.5 | 53 (29.4%) | 1 (0.6%) | 66 (36.7%) | 41 (22.8%) | 14 (7.8%) | 5 (2.8%) |
| `fixed_dense_no_rerank` | 0.7 | 53 (29.4%) | 1 (0.6%) | 66 (36.7%) | 44 (24.4%) | 13 (7.2%) | 3 (1.7%) |
| `fixed_dense_rerank` | 0.3 | 55 (30.6%) | 0 (0.0%) | 64 (35.6%) | 37 (20.6%) | 17 (9.4%) | 7 (3.9%) |
| `fixed_dense_rerank` | 0.5 | 55 (30.6%) | 0 (0.0%) | 64 (35.6%) | 41 (22.8%) | 13 (7.2%) | 7 (3.9%) |
| `fixed_dense_rerank` | 0.7 | 55 (30.6%) | 0 (0.0%) | 64 (35.6%) | 44 (24.4%) | 13 (7.2%) | 4 (2.2%) |
| `fixed_hybrid_no_rerank` | 0.3 | 55 (30.6%) | 0 (0.0%) | 63 (35.0%) | 37 (20.6%) | 21 (11.7%) | 4 (2.2%) |
| `fixed_hybrid_no_rerank` | 0.5 | 55 (30.6%) | 0 (0.0%) | 63 (35.0%) | 41 (22.8%) | 18 (10.0%) | 3 (1.7%) |
| `fixed_hybrid_no_rerank` | 0.7 | 55 (30.6%) | 0 (0.0%) | 63 (35.0%) | 47 (26.1%) | 12 (6.7%) | 3 (1.7%) |
| `fixed_hybrid_rerank` | 0.3 | 56 (31.1%) | 0 (0.0%) | 64 (35.6%) | 37 (20.6%) | 18 (10.0%) | 5 (2.8%) |
| `fixed_hybrid_rerank` | 0.5 | 56 (31.1%) | 0 (0.0%) | 64 (35.6%) | 41 (22.8%) | 15 (8.3%) | 4 (2.2%) |
| `fixed_hybrid_rerank` | 0.7 | 56 (31.1%) | 0 (0.0%) | 64 (35.6%) | 47 (26.1%) | 10 (5.6%) | 3 (1.7%) |
| `structure_dense_no_rerank` | 0.3 | 59 (32.8%) | 0 (0.0%) | 65 (36.1%) | 35 (19.4%) | 11 (6.1%) | 10 (5.6%) |
| `structure_dense_no_rerank` | 0.5 | 59 (32.8%) | 0 (0.0%) | 65 (36.1%) | 41 (22.8%) | 8 (4.4%) | 7 (3.9%) |
| `structure_dense_no_rerank` | 0.7 | 59 (32.8%) | 0 (0.0%) | 65 (36.1%) | 44 (24.4%) | 7 (3.9%) | 5 (2.8%) |
| `structure_dense_rerank` | 0.3 | 58 (32.2%) | 0 (0.0%) | 62 (34.4%) | 35 (19.4%) | 20 (11.1%) | 5 (2.8%) |
| `structure_dense_rerank` | 0.5 | 58 (32.2%) | 0 (0.0%) | 62 (34.4%) | 41 (22.8%) | 17 (9.4%) | 2 (1.1%) |
| `structure_dense_rerank` | 0.7 | 58 (32.2%) | 0 (0.0%) | 62 (34.4%) | 44 (24.4%) | 15 (8.3%) | 1 (0.6%) |
| `structure_hybrid_no_rerank` | 0.3 | 53 (29.4%) | 0 (0.0%) | 66 (36.7%) | 38 (21.1%) | 18 (10.0%) | 5 (2.8%) |
| `structure_hybrid_no_rerank` | 0.5 | 53 (29.4%) | 0 (0.0%) | 66 (36.7%) | 42 (23.3%) | 15 (8.3%) | 4 (2.2%) |
| `structure_hybrid_no_rerank` | 0.7 | 53 (29.4%) | 0 (0.0%) | 66 (36.7%) | 46 (25.6%) | 12 (6.7%) | 3 (1.7%) |
| `structure_hybrid_rerank` | 0.3 | 57 (31.7%) | 0 (0.0%) | 65 (36.1%) | 36 (20.0%) | 16 (8.9%) | 6 (3.3%) |
| `structure_hybrid_rerank` | 0.5 | 57 (31.7%) | 0 (0.0%) | 65 (36.1%) | 41 (22.8%) | 13 (7.2%) | 4 (2.2%) |
| `structure_hybrid_rerank` | 0.7 | 57 (31.7%) | 0 (0.0%) | 65 (36.1%) | 44 (24.4%) | 11 (6.1%) | 3 (1.7%) |
