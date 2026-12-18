# LLM Judge Calibration Report

- Source CSV: `artifacts/judge_calibration_100.csv`

| Split | N | Cohen's Kappa | Accuracy | Precision | Recall | TP | FP | FN | TN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `dev` | 50 | 0.9587 | 0.9800 | 0.9667 | 1.0000 | 29 | 1 | 0 | 20 |
| `test` | 50 | 0.8780 | 0.9400 | 0.9000 | 1.0000 | 27 | 3 | 0 | 20 |
| `overall` | 100 | 0.9180 | 0.9600 | 0.9333 | 1.0000 | 56 | 4 | 0 | 40 |
