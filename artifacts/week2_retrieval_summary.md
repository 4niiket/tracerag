# Week 2 Retrieval Sweep Summary

- Benchmark queries: **180** (150 answerable)
- Token budget: **2048** tokens (`pack_to_token_budget`)
- Timing protocol: **10** warm-up queries discarded, **3** timed retrieval+rerank passes across all queries

| Config | Chunker | Mode | Rerank | Pool Recall@30 | Packed Recall@2048 | MRR (Ranked) | MRR (Packed) | P50 Embed (ms) | P50 Search (ms) | P50 Rerank (ms) | P50 Total (ms) | P95 Total (ms) |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `fixed_dense_no_rerank` | `fixed` | `dense` | no | 0.4099 | 0.1759 | 0.1285 | 0.1100 | 16.47 | 1.07 | 0.00 | 17.54 | 37.47 |
| `fixed_dense_rerank` | `fixed` | `dense` | yes | 0.4099 | 0.1922 | 0.1424 | 0.1244 | 11.93 | 1.03 | 1953.25 | 1967.87 | 2063.41 |
| `fixed_hybrid_no_rerank` | `fixed` | `hybrid` | no | 0.3656 | 0.1362 | 0.1007 | 0.0833 | 23.36 | 63.12 | 0.00 | 85.63 | 207.38 |
| `fixed_hybrid_rerank` | `fixed` | `hybrid` | yes | 0.3656 | 0.2027 | 0.1613 | 0.1456 | 11.84 | 65.66 | 1848.12 | 1933.39 | 2052.49 |
| `structure_dense_no_rerank` | `structure` | `dense` | no | 0.3949 | 0.2216 | 0.1334 | 0.1217 | 15.90 | 1.74 | 0.00 | 17.63 | 31.30 |
| `structure_dense_rerank` | `structure` | `dense` | yes | 0.3949 | 0.1852 | 0.1246 | 0.1078 | 12.02 | 1.61 | 1900.78 | 1915.34 | 1997.49 |
| `structure_hybrid_no_rerank` | `structure` | `hybrid` | no | 0.3578 | 0.1383 | 0.1113 | 0.0947 | 23.95 | 91.39 | 0.00 | 112.93 | 290.27 |
| `structure_hybrid_rerank` | `structure` | `hybrid` | yes | 0.3578 | 0.2044 | 0.1339 | 0.1224 | 16.28 | 106.28 | 2699.87 | 2848.12 | 3444.75 |
