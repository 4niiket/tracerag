"""Build data/benchmark_v1.jsonl combining 150 FinanceBench queries with 30 unanswerables."""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass
from pathlib import Path

from src.ingestion.align_offsets import (
    ALIGNED_SPANS_PATH,
    OFFSET_AUDIT_PATH,
    align_financebench_offsets,
)
from src.ingestion.parse_pdfs import PARSED_DOC_DIR, load_financebench_records
from src.schemas import BenchmarkQuery, CharSpan

logger = logging.getLogger(__name__)

BENCHMARK_OUTPUT_PATH = Path("data/benchmark_v1.jsonl")


@dataclass(frozen=True)
class UnanswerableSpec:
    """Specification for a verified cross-company unanswerable negative query."""

    query_id: str
    question: str
    missing_entity: str
    missing_year: int | None = None
    is_out_of_corpus_entity: bool = False


UNANSWERABLE_SPECS: tuple[UnanswerableSpec, ...] = (
    # Group A: Cross-company queries pairing a corpus company with a zero-mention peer
    UnanswerableSpec(
        query_id="unans_001",
        question=(
            "How did Tesla's FY2022 capital expenditures compare to Boeing's FY2022 "
            "capital expenditures?"
        ),
        missing_entity="Tesla",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_002",
        question="Did ExxonMobil or AES Corporation report higher FY2022 operating income?",
        missing_entity="ExxonMobil",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_003",
        question=(
            "How did Deere & Company's FY2022 gross margin compare to 3M's FY2022 gross margin?"
        ),
        missing_entity="Deere & Company",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_004",
        question=(
            "What was Micron Technology's FY2022 R&D expense relative to "
            "AMD's FY2022 R&D expense?"
        ),
        missing_entity="Micron Technology",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_005",
        question=(
            "How did Vertex Pharmaceuticals' FY2021 operating cash flow compare to "
            "Pfizer's FY2021 operating cash flow?"
        ),
        missing_entity="Vertex Pharmaceuticals",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_006",
        question="Did Chipotle or PepsiCo achieve a higher operating margin in FY2022?",
        missing_entity="Chipotle",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_007",
        question="How did Lowe's FY2023 total revenue compare to Best Buy's FY2023 total revenue?",
        missing_entity="Lowe's",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_008",
        question=(
            "What was Southwest Airlines' FY2022 total debt compared to "
            "Boeing's FY2022 total debt?"
        ),
        missing_entity="Southwest Airlines",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_009",
        question=(
            "How did CrowdStrike's FY2023 subscription revenue growth compare to "
            "Microsoft's FY2023 revenue growth?"
        ),
        missing_entity="CrowdStrike",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_010",
        question="Did Palo Alto Networks or Adobe generate higher free cash flow in FY2022?",
        missing_entity="Palo Alto Networks",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_011",
        question=(
            "What was Spotify's FY2017 gross profit compared to Netflix's FY2017 gross profit?"
        ),
        missing_entity="Spotify",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_012",
        question="How did Airbnb's FY2022 net income compare to MGM Resorts' FY2022 net income?",
        missing_entity="Airbnb",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_013",
        question="Did Palantir or Lockheed Martin report higher FY2022 operating cash flow?",
        missing_entity="Palantir",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_014",
        question="How did Datadog's FY2022 gross margin compare to Corning's FY2022 gross margin?",
        missing_entity="Datadog",
        is_out_of_corpus_entity=True,
    ),
    UnanswerableSpec(
        query_id="unans_015",
        question="What was Shopify's FY2022 total revenue compared to PayPal's FY2022 revenue?",
        missing_entity="Shopify",
        is_out_of_corpus_entity=True,
    ),
    # Group B: Cross-company temporal-gap queries strictly beyond target company's max doc_period
    UnanswerableSpec(
        query_id="unans_016",
        question="How did Walmart's FY2022 total revenue compare to Costco's FY2021 total revenue?",
        missing_entity="Walmart",
        missing_year=2022,
    ),
    UnanswerableSpec(
        query_id="unans_017",
        question="Did Block or PayPal report higher FY2022 net revenue?",
        missing_entity="Block",
        missing_year=2022,
    ),
    UnanswerableSpec(
        query_id="unans_018",
        question=(
            "How did Kraft Heinz's FY2022 operating income compare to "
            "General Mills' FY2022 operating income?"
        ),
        missing_entity="Kraft Heinz",
        missing_year=2022,
    ),
    UnanswerableSpec(
        query_id="unans_019",
        question="Did Amazon or Microsoft report higher FY2023 cloud operating income?",
        missing_entity="Amazon",
        missing_year=2023,
    ),
    UnanswerableSpec(
        query_id="unans_020",
        question=(
            "How did Netflix's FY2022 operating cash flow compare to "
            "Verizon's FY2022 operating cash flow?"
        ),
        missing_entity="Netflix",
        missing_year=2022,
    ),
    UnanswerableSpec(
        query_id="unans_021",
        question="How did Costco's FY2023 gross margin compare to Best Buy's FY2023 gross margin?",
        missing_entity="Costco",
        missing_year=2023,
    ),
    UnanswerableSpec(
        query_id="unans_022",
        question="Did Walmart or Best Buy report higher FY2023 total revenue?",
        missing_entity="Walmart",
        missing_year=2023,
    ),
    UnanswerableSpec(
        query_id="unans_023",
        question=(
            "How did Kraft Heinz's FY2022 capital expenditures compare to "
            "PepsiCo's FY2022 capital expenditures?"
        ),
        missing_entity="Kraft Heinz",
        missing_year=2022,
    ),
    UnanswerableSpec(
        query_id="unans_024",
        question="Did Activision Blizzard or Microsoft report higher FY2023 R&D expense?",
        missing_entity="Activision Blizzard",
        missing_year=2023,
    ),
    UnanswerableSpec(
        query_id="unans_025",
        question=(
            "How did Block's FY2022 gross profit compare to American Express's FY2022 net income?"
        ),
        missing_entity="Block",
        missing_year=2022,
    ),
    UnanswerableSpec(
        query_id="unans_026",
        question=(
            "How did Amazon's FY2022 capital expenditures compare to "
            "Walmart's FY2020 capital expenditures?"
        ),
        missing_entity="Amazon",
        missing_year=2022,
    ),
    UnanswerableSpec(
        query_id="unans_027",
        question="Did Netflix or Adobe achieve higher FY2022 diluted EPS?",
        missing_entity="Netflix",
        missing_year=2022,
    ),
    UnanswerableSpec(
        query_id="unans_028",
        question=(
            "How did Adobe's FY2024 total revenue compare to Microsoft's FY2023 total revenue?"
        ),
        missing_entity="Adobe",
        missing_year=2024,
    ),
    UnanswerableSpec(
        query_id="unans_029",
        question="Did Nike or Ulta Beauty report higher FY2024 net income?",
        missing_entity="Nike",
        missing_year=2024,
    ),
    UnanswerableSpec(
        query_id="unans_030",
        question=(
            "How did Boeing's FY2024 operating cash flow compare to "
            "Lockheed Martin's FY2022 operating cash flow?"
        ),
        missing_entity="Boeing",
        missing_year=2024,
    ),
)


def verify_no_leakage(
    specs: tuple[UnanswerableSpec, ...],
    records: list[dict],
    parsed_dir: Path = PARSED_DOC_DIR,
) -> None:
    """Verify that none of the unanswerable specs leak via corpus docs or comparative tables."""
    max_period_by_company: dict[str, int] = {}
    for row in records:
        company = row["company"]
        period = int(row["doc_period"])
        max_period_by_company[company] = max(max_period_by_company.get(company, 0), period)

    parsed_texts = {
        p.stem: p.read_text(encoding="utf-8")
        for p in sorted(parsed_dir.glob("*.txt"))
    }
    if not parsed_texts:
        raise FileNotFoundError(f"No parsed documents found in {parsed_dir}")

    for spec in specs:
        if spec.is_out_of_corpus_entity:
            if spec.missing_entity in max_period_by_company:
                raise ValueError(
                    f"Leakage detected for {spec.query_id}: {spec.missing_entity} is in corpus"
                )
            pattern = re.compile(r"\b" + re.escape(spec.missing_entity) + r"\b", re.IGNORECASE)
            for doc_id, text in parsed_texts.items():
                if pattern.search(text):
                    raise ValueError(
                        f"Leakage detected for {spec.query_id}: "
                        f"'{spec.missing_entity}' found in {doc_id}"
                    )
        else:
            if spec.missing_year is None:
                raise ValueError(f"Spec {spec.query_id} requires missing_year")
            if spec.missing_entity not in max_period_by_company:
                raise ValueError(
                    f"Expected corpus company '{spec.missing_entity}' not found for {spec.query_id}"
                )
            max_period = max_period_by_company[spec.missing_entity]
            if spec.missing_year <= max_period:
                raise ValueError(
                    f"Comparative prior-year leakage risk for {spec.query_id}: "
                    f"{spec.missing_entity} queried for FY{spec.missing_year}, "
                    f"but corpus contains filings up to {max_period}"
                )

            # Check cross-doc mentions (e.g., M&A notes) pairing entity + year + financial terms
            entity_pat = re.compile(r"\b" + re.escape(spec.missing_entity) + r"\b", re.IGNORECASE)
            year_pat = re.compile(rf"\b(?:FY\s*)?{spec.missing_year}\b")
            for doc_id, text in parsed_texts.items():
                if doc_id.upper().startswith(spec.missing_entity.upper().replace(" ", "")):
                    continue
                for match in entity_pat.finditer(text):
                    window = text[max(0, match.start() - 250) : match.end() + 250]
                    if year_pat.search(window) and re.search(
                        r"\b(?:revenue|income|cash flow|eps|r&d|research and development|margin)\b",
                        window,
                        re.IGNORECASE,
                    ):
                        logger.warning(
                            "Cross-doc mention check for %s in %s: %r",
                            spec.query_id,
                            doc_id,
                            window[:180],
                        )


def _load_or_compute_spans(
    spans_path: Path = ALIGNED_SPANS_PATH,
    parsed_dir: Path = PARSED_DOC_DIR,
) -> dict[str, list[CharSpan]]:
    if spans_path.exists():
        raw = json.loads(spans_path.read_text(encoding="utf-8"))
        return {
            qid: [CharSpan.model_validate(item) for item in items]
            for qid, items in raw.items()
        }
    spans_map, _ = align_financebench_offsets(
        parsed_dir=parsed_dir,
        audit_path=OFFSET_AUDIT_PATH,
        spans_output_path=spans_path,
    )
    return spans_map


def build_benchmark(
    output_path: Path = BENCHMARK_OUTPUT_PATH,
    parsed_dir: Path = PARSED_DOC_DIR,
    spans_path: Path = ALIGNED_SPANS_PATH,
) -> list[BenchmarkQuery]:
    """Combine 150 FinanceBench queries with 30 verified unanswerables into JSONL."""
    records = load_financebench_records()
    spans_map = _load_or_compute_spans(spans_path=spans_path, parsed_dir=parsed_dir)

    verify_no_leakage(UNANSWERABLE_SPECS, records, parsed_dir=parsed_dir)

    queries: list[BenchmarkQuery] = []
    for row in records:
        qid = row["financebench_id"]
        gold_spans = spans_map.get(qid, [])
        if not gold_spans:
            raise ValueError(f"Missing aligned gold_spans for answerable query {qid}")
        queries.append(
            BenchmarkQuery(
                query_id=qid,
                question=row["question"],
                answer=row["answer"],
                is_answerable=True,
                gold_spans=gold_spans,
            )
        )

    for spec in UNANSWERABLE_SPECS:
        queries.append(
            BenchmarkQuery(
                query_id=spec.query_id,
                question=spec.question,
                answer="",
                is_answerable=False,
                gold_spans=[],
            )
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        for query in queries:
            f.write(query.model_dump_json() + "\n")

    return queries


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    built = build_benchmark()
    ans_count = sum(1 for q in built if q.is_answerable)
    unans_count = sum(1 for q in built if not q.is_answerable)
    print(
        f"Built {BENCHMARK_OUTPUT_PATH}: {len(built)} total queries "
        f"({ans_count} answerable, {unans_count} unanswerable)"
    )
