# TraceRAG Final Results & Paired Bootstrap Summary

- Benchmark: **180** queries (**150** answerable, **30** unanswerable)
- Bootstrap: **1000** paired resamples (`seed=42`, 95% percentile CIs), recall cutoff `threshold=0.5`
- Paired delta baseline: `fixed_dense_no_rerank`
- Statistical power note: At `n=150`/`n=180`, 95% CIs span ~±6–7 pp; at `n=30` unanswerable negatives, abstention 95% CIs are inherently wide (a single query shifts accuracy by 3.3 pp).

## Accuracy, Span Recall@2048 & MRR (with 95% Bootstrap CIs)

| Config | Overall Acc (n=180) | Answerable Acc (n=150) | Abstention Acc (n=30) | Packed Recall@2048 | MRR (Packed) | Δ Answerable Acc vs Baseline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `fixed_dense_no_rerank` | 29.4% [22.8, 36.1] | 16.0% [10.0, 22.0] | 96.7% [90.0, 100.0] | 0.1759 [0.1258, 0.2273] | 0.1100 [0.0711, 0.1589] | 0.0 pp (ref) |
| `fixed_dense_rerank` | 30.6% [24.4, 37.2] | 16.7% [11.3, 22.7] | 100.0% [100.0, 100.0] | 0.1922 [0.1371, 0.2543] | 0.1244 [0.0839, 0.1700] | +0.7 pp [-5.3, +6.7] |
| `fixed_hybrid_no_rerank` | 30.6% [23.9, 37.2] | 16.7% [11.3, 22.7] | 100.0% [100.0, 100.0] | 0.1362 [0.0871, 0.1885] | 0.0833 [0.0478, 0.1222] | +0.7 pp [-4.7, +6.0] |
| `fixed_hybrid_rerank` | 31.1% [24.4, 37.8] | 17.3% [11.3, 23.3] | 100.0% [100.0, 100.0] | 0.2027 [0.1479, 0.2672] | 0.1456 [0.1000, 0.1978] | +1.3 pp [-4.7, +7.3] |
| `structure_dense_no_rerank` | 32.8% [26.1, 39.4] | 19.3% [12.7, 26.0] | 100.0% [100.0, 100.0] | 0.2216 [0.1633, 0.2806] | 0.1217 [0.0805, 0.1701] | +3.3 pp [-2.0, +9.3] |
| `structure_dense_rerank` | 32.2% [25.6, 38.9] | 18.7% [13.3, 25.3] | 100.0% [100.0, 100.0] | 0.1852 [0.1303, 0.2463] | 0.1078 [0.0661, 0.1517] | +2.7 pp [-4.0, +9.3] |
| `structure_hybrid_no_rerank` | 29.4% [23.3, 35.6] | 15.3% [10.0, 21.3] | 100.0% [100.0, 100.0] | 0.1383 [0.0885, 0.1901] | 0.0947 [0.0527, 0.1347] | -0.7 pp [-6.0, +4.0] |
| `structure_hybrid_rerank` | 31.7% [25.6, 38.9] | 18.0% [12.0, 24.0] | 100.0% [100.0, 100.0] | 0.2044 [0.1452, 0.2673] | 0.1224 [0.0785, 0.1699] | +2.0 pp [-5.3, +8.7] |

## Stage Latency Breakdown (ms)

| Config | Retrieval P50 | Retrieval P95 | Rerank P50 | Rerank P95 | Retr+Rerank P50 | Retr+Rerank P95 | Generate P50 | Generate P95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `fixed_dense_no_rerank` | 17.52 | 30.97 | 0.00 | 0.00 | 17.52 | 30.97 | 40338.3 | 52043.5 |
| `fixed_dense_rerank` | 13.12 | 19.64 | 1960.45 | 2009.72 | 1974.09 | 2024.19 | 38908.8 | 47306.7 |
| `fixed_hybrid_no_rerank` | 85.06 | 203.73 | 0.00 | 0.00 | 85.06 | 203.73 | 38177.9 | 46857.4 |
| `fixed_hybrid_rerank` | 75.84 | 194.10 | 1850.64 | 1881.63 | 1932.25 | 2018.07 | 40995.1 | 51019.3 |
| `structure_dense_no_rerank` | 17.64 | 30.48 | 0.00 | 0.00 | 17.64 | 30.48 | 39239.3 | 53028.1 |
| `structure_dense_rerank` | 13.57 | 19.45 | 1901.28 | 1920.96 | 1915.44 | 1937.70 | 38178.2 | 50189.2 |
| `structure_hybrid_no_rerank` | 113.63 | 291.88 | 0.00 | 0.00 | 113.63 | 291.88 | 37638.1 | 46000.1 |
| `structure_hybrid_rerank` | 118.33 | 291.11 | 2682.33 | 2863.26 | 2841.71 | 3090.82 | 38562.6 | 48924.0 |
