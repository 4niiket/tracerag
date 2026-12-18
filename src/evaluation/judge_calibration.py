"""LLM judge calibration export (100 stratified traces) and Cohen's kappa scoring."""

from __future__ import annotations

import argparse
import csv
import logging
import random
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from src.evaluation.oracle import BENCHMARK_PATH, load_benchmark
from src.runner import RUNS_DIR, SWEEP_CONFIGS
from src.schemas import TraceRecord

logger = logging.getLogger(__name__)

CALIBRATION_CSV_PATH = Path("artifacts/judge_calibration_100.csv")
CALIBRATION_REPORT_PATH = Path("artifacts/judge_calibration_report.md")

CSV_COLUMNS = (
    "trace_uid",
    "config_name",
    "query_id",
    "split",
    "is_answerable",
    "question",
    "gold_answer",
    "model_answer",
    "llm_judge_correct",
    "human_correct",
)


@dataclass(frozen=True)
class BinaryMetrics:
    """Binary agreement metrics comparing LLM judge verdicts against human labels."""

    n: int
    tp: int
    fp: int
    fn: int
    tn: int
    accuracy: float
    precision: float
    recall: float
    cohens_kappa: float


def compute_cohens_kappa(
    human_labels: Sequence[bool | int],
    judge_labels: Sequence[bool | int],
) -> float:
    """Compute raw Cohen's kappa between human ground-truth and LLM judge binary labels."""
    if len(human_labels) != len(judge_labels):
        raise ValueError(
            f"Label length mismatch: {len(human_labels)} human vs {len(judge_labels)} judge"
        )
    n = len(human_labels)
    if n == 0:
        raise ValueError("Cannot compute Cohen's kappa on an empty label sequence")

    h = [1 if bool(x) else 0 for x in human_labels]
    j = [1 if bool(x) else 0 for x in judge_labels]

    tp = sum(1 for hv, jv in zip(h, j, strict=True) if hv == 1 and jv == 1)
    fp = sum(1 for hv, jv in zip(h, j, strict=True) if hv == 0 and jv == 1)
    fn = sum(1 for hv, jv in zip(h, j, strict=True) if hv == 1 and jv == 0)
    tn = sum(1 for hv, jv in zip(h, j, strict=True) if hv == 0 and jv == 0)

    p_o = (tp + tn) / n
    p_h_pos = (tp + fn) / n
    p_j_pos = (tp + fp) / n
    p_e = (p_h_pos * p_j_pos) + ((1.0 - p_h_pos) * (1.0 - p_j_pos))

    denom = 1.0 - p_e
    if abs(denom) < 1e-12:
        return 1.0 if abs(p_o - 1.0) < 1e-12 else 0.0
    return (p_o - p_e) / denom


def compute_binary_metrics(
    human_labels: Sequence[bool | int],
    judge_labels: Sequence[bool | int],
) -> BinaryMetrics:
    """Compute confusion matrix, accuracy, precision, recall, and Cohen's kappa."""
    if len(human_labels) != len(judge_labels):
        raise ValueError(
            f"Label length mismatch: {len(human_labels)} human vs {len(judge_labels)} judge"
        )
    n = len(human_labels)
    if n == 0:
        raise ValueError("Cannot compute metrics on an empty label sequence")

    h = [1 if bool(x) else 0 for x in human_labels]
    j = [1 if bool(x) else 0 for x in judge_labels]

    tp = sum(1 for hv, jv in zip(h, j, strict=True) if hv == 1 and jv == 1)
    fp = sum(1 for hv, jv in zip(h, j, strict=True) if hv == 0 and jv == 1)
    fn = sum(1 for hv, jv in zip(h, j, strict=True) if hv == 1 and jv == 0)
    tn = sum(1 for hv, jv in zip(h, j, strict=True) if hv == 0 and jv == 0)

    accuracy = (tp + tn) / n
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    kappa = compute_cohens_kappa(h, j)

    return BinaryMetrics(
        n=n,
        tp=tp,
        fp=fp,
        fn=fn,
        tn=tn,
        accuracy=accuracy,
        precision=precision,
        recall=recall,
        cohens_kappa=kappa,
    )


def _round_robin_by_config(items: list[dict], rng: random.Random) -> list[dict]:
    by_cfg: dict[str, list[dict]] = defaultdict(list)
    for row in items:
        by_cfg[row["config_name"]].append(row)
    for cfg_rows in by_cfg.values():
        cfg_rows.sort(key=lambda r: r["trace_uid"])
        rng.shuffle(cfg_rows)

    ordered: list[dict] = []
    cfg_names = sorted(by_cfg.keys())
    idx = 0
    while len(ordered) < len(items):
        progressed = False
        for cfg in cfg_names:
            if idx < len(by_cfg[cfg]):
                ordered.append(by_cfg[cfg][idx])
                progressed = True
        if not progressed:
            break
        idx += 1
    return ordered


def sample_stratified_traces(
    candidates: list[dict],
    *,
    total: int = 100,
    seed: int = 42,
) -> list[dict]:
    """Sample ``total`` stratified traces with a balanced 50/50 deterministic dev/test split."""
    if not candidates:
        raise ValueError("No candidate traces available for calibration export")

    rng = random.Random(seed)
    target = min(total, len(candidates))

    buckets: dict[str, list[dict]] = {
        "answerable_pass": [],
        "answerable_fail": [],
        "unanswerable": [],
    }
    for row in candidates:
        if not row["is_answerable"]:
            buckets["unanswerable"].append(row)
        elif row["llm_judge_correct"]:
            buckets["answerable_pass"].append(row)
        else:
            buckets["answerable_fail"].append(row)

    ordered_buckets = {
        name: _round_robin_by_config(rows, rng) for name, rows in buckets.items()
    }

    # Target ~40% answerable_pass, ~40% answerable_fail, ~20% unanswerable (adaptive if sparse)
    desired_weights = {
        "answerable_pass": 0.40,
        "answerable_fail": 0.40,
        "unanswerable": 0.20,
    }
    quotas: dict[str, int] = {}
    for name, w in desired_weights.items():
        quotas[name] = min(len(ordered_buckets[name]), round(target * w))

    # Fill any deficit from remaining available items across buckets
    taken: dict[str, list[dict]] = {
        name: ordered_buckets[name][: quotas[name]] for name in ordered_buckets
    }
    selected_count = sum(len(v) for v in taken.values())
    if selected_count < target:
        for name in ("answerable_fail", "answerable_pass", "unanswerable"):
            need = target - selected_count
            if need <= 0:
                break
            extras = ordered_buckets[name][len(taken[name]) : len(taken[name]) + need]
            taken[name].extend(extras)
            selected_count += len(extras)

    # Assign 50/50 dev/test split stratified within each bucket
    sampled: list[dict] = []
    dev_target = target // 2
    dev_count = 0
    test_count = 0

    for name in ("answerable_pass", "answerable_fail", "unanswerable"):
        bucket_rows = taken[name]
        for idx, row in enumerate(bucket_rows):
            assign_dev = (idx % 2 == 0 and dev_count < dev_target) or (
                test_count >= (target - dev_target)
            )
            split_label = "dev" if assign_dev else "test"
            if split_label == "dev":
                dev_count += 1
            else:
                test_count += 1
            sampled.append({**row, "split": split_label, "human_correct": ""})

    sampled.sort(key=lambda r: (0 if r["split"] == "dev" else 1, r["trace_uid"]))
    return sampled


def export_calibration_csv(
    *,
    benchmark_path: Path = BENCHMARK_PATH,
    runs_dir: Path = RUNS_DIR,
    output_path: Path = CALIBRATION_CSV_PATH,
    total: int = 100,
    seed: int = 42,
) -> list[dict]:
    """Export 100 stratified traces across configs to ``artifacts/judge_calibration_100.csv``."""
    queries = load_benchmark(benchmark_path)
    query_by_id = {q.query_id: q for q in queries}

    candidates: list[dict] = []
    config_names = [cfg.name for cfg in SWEEP_CONFIGS]
    for cfg_name in config_names:
        run_path = runs_dir / f"{cfg_name}.jsonl"
        if not run_path.exists():
            continue
        with run_path.open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                tr = TraceRecord.model_validate_json(line)
                q = query_by_id.get(tr.query_id)
                if q is None:
                    continue
                candidates.append(
                    {
                        "trace_uid": f"{cfg_name}::{tr.query_id}",
                        "config_name": cfg_name,
                        "query_id": tr.query_id,
                        "is_answerable": q.is_answerable,
                        "question": q.question,
                        "gold_answer": q.answer,
                        "model_answer": tr.model_answer,
                        "llm_judge_correct": 1 if tr.rag_correct else 0,
                    }
                )

    sampled = sample_stratified_traces(candidates, total=total, seed=seed)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(CSV_COLUMNS))
        writer.writeheader()
        for row in sampled:
            writer.writerow({col: row[col] for col in CSV_COLUMNS})

    return sampled


def _parse_bool_label(raw: str, *, field_name: str, trace_uid: str) -> int:
    norm = raw.strip().lower()
    if norm in {"1", "true", "yes", "y", "correct"}:
        return 1
    if norm in {"0", "false", "no", "n", "incorrect"}:
        return 0
    raise ValueError(
        f"Invalid or missing '{field_name}' label ({raw!r}) for trace_uid={trace_uid}"
    )


def score_calibration_csv(
    *,
    csv_path: Path = CALIBRATION_CSV_PATH,
    report_path: Path = CALIBRATION_REPORT_PATH,
) -> dict[str, BinaryMetrics]:
    """Score labeled ``judge_calibration_100.csv`` on dev/test splits and write Markdown."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Calibration CSV not found: {csv_path}")

    by_split: dict[str, tuple[list[int], list[int]]] = {
        "dev": ([], []),
        "test": ([], []),
    }
    all_human: list[int] = []
    all_judge: list[int] = []

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            uid = row["trace_uid"]
            split = row["split"].strip().lower()
            if split not in by_split:
                raise ValueError(f"Unexpected split {split!r} for trace_uid={uid}")
            judge_lbl = _parse_bool_label(
                row["llm_judge_correct"], field_name="llm_judge_correct", trace_uid=uid
            )
            human_lbl = _parse_bool_label(
                row["human_correct"], field_name="human_correct", trace_uid=uid
            )
            by_split[split][0].append(human_lbl)
            by_split[split][1].append(judge_lbl)
            all_human.append(human_lbl)
            all_judge.append(judge_lbl)

    results = {
        "dev": compute_binary_metrics(by_split["dev"][0], by_split["dev"][1]),
        "test": compute_binary_metrics(by_split["test"][0], by_split["test"][1]),
        "overall": compute_binary_metrics(all_human, all_judge),
    }

    lines = [
        "# LLM Judge Calibration Report",
        "",
        f"- Source CSV: `{csv_path}`",
        "",
        "| Split | N | Cohen's Kappa | Accuracy | Precision | Recall | TP | FP | FN | TN |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for split_name in ("dev", "test", "overall"):
        m = results[split_name]
        lines.append(
            f"| `{split_name}` | {m.n} | {m.cohens_kappa:.4f} | {m.accuracy:.4f} "
            f"| {m.precision:.4f} | {m.recall:.4f} | {m.tp} | {m.fp} | {m.fn} | {m.tn} |"
        )
    lines.append("")

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Export or score TraceRAG judge calibration.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--export", action="store_true", help="Export 100 stratified traces to CSV.")
    group.add_argument("--score", action="store_true", help="Score labeled calibration CSV.")
    parser.add_argument("--total", type=int, default=100, help="Total traces to export.")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic sampling seed.")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    if args.export:
        sampled = export_calibration_csv(total=args.total, seed=args.seed)
        dev_n = sum(1 for r in sampled if r["split"] == "dev")
        test_n = sum(1 for r in sampled if r["split"] == "test")
        print(
            f"Exported {len(sampled)} stratified traces ({dev_n} dev, {test_n} test) "
            f"to {CALIBRATION_CSV_PATH}"
        )
    elif args.score:
        metrics = score_calibration_csv()
        print(
            f"Calibration scored -> dev kappa={metrics['dev'].cohens_kappa:.4f} "
            f"(N={metrics['dev'].n}), test kappa={metrics['test'].cohens_kappa:.4f} "
            f"(N={metrics['test'].n}). Report saved to {CALIBRATION_REPORT_PATH}"
        )


if __name__ == "__main__":
    main()
