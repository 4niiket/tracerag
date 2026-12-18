"""Download FinanceBench SEC filings and extract normalized document text."""

from __future__ import annotations

import base64
import logging
import os
import re
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pymupdf
import requests
from datasets import load_dataset

logger = logging.getLogger(__name__)

DEFAULT_DATASET_NAME = "PatronusAI/financebench"
GITHUB_PDF_BASE = "https://raw.githubusercontent.com/patronus-ai/financebench/main/pdfs"
RAW_PDF_DIR = Path("data/raw_pdfs")
PARSED_DOC_DIR = Path("data/parsed_docs")

_USER_AGENT = (
    "Mozilla/5.0 (compatible; TraceRAG/0.1; +https://github.com/patronus-ai/financebench)"
)


def load_financebench_records(dataset_name: str = DEFAULT_DATASET_NAME) -> list[dict]:
    """Load the FinanceBench Hugging Face dataset, falling back to local cache offline."""
    try:
        ds = load_dataset(dataset_name, split="train")
    except Exception:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        ds = load_dataset(dataset_name, split="train")
    return list(ds)


def normalize_text(text: str) -> str:
    """Normalize extracted PDF text while preserving paragraph breaks."""
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\xa0", " ").replace("\u200b", "").replace("\ufeff", "")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    normalized = "\n".join(lines)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)
    return normalized.strip()


def resolve_pdf_url(doc_link: str) -> str:
    """Unwrap HTML pdfTarget redirect wrappers when present in doc_link."""
    if not doc_link:
        return ""
    parsed = urlparse(doc_link)
    params = parse_qs(parsed.query)
    if "pdfTarget" in params and params["pdfTarget"]:
        encoded = params["pdfTarget"][0]
        try:
            decoded = base64.b64decode(encoded).decode("utf-8")
            if decoded.startswith("http"):
                return decoded
        except Exception:
            pass
    return doc_link


def _is_valid_pdf(pdf_path: Path) -> bool:
    """Verify that a local file is a non-empty, readable PDF."""
    if not pdf_path.exists() or pdf_path.stat().st_size < 512:
        return False
    try:
        with pdf_path.open("rb") as f:
            header = f.read(1024)
        if b"%PDF" not in header:
            return False
        with pymupdf.open(pdf_path) as doc:
            return len(doc) > 0
    except Exception:
        return False


def download_pdf(
    doc_id: str,
    doc_link: str,
    raw_dir: Path = RAW_PDF_DIR,
    timeout: int = 30,
) -> Path:
    """Download a PDF for ``doc_id`` if missing/invalid, with GitHub mirror fallback."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    dest_path = raw_dir / f"{doc_id}.pdf"
    if _is_valid_pdf(dest_path):
        return dest_path

    candidate_urls: list[str] = []
    resolved = resolve_pdf_url(doc_link)
    if resolved:
        candidate_urls.append(resolved)
    mirror_url = f"{GITHUB_PDF_BASE}/{doc_id}.pdf"
    if mirror_url not in candidate_urls:
        candidate_urls.append(mirror_url)

    last_error: str = "no candidate URLs"
    headers = {"User-Agent": _USER_AGENT}
    for url in candidate_urls:
        try:
            resp = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
            resp.raise_for_status()
            if b"%PDF" not in resp.content[:1024]:
                last_error = f"non-PDF response from {url}"
                continue
            tmp_path = raw_dir / f".{doc_id}.pdf.tmp"
            tmp_path.write_bytes(resp.content)
            if _is_valid_pdf(tmp_path):
                tmp_path.replace(dest_path)
                return dest_path
            tmp_path.unlink(missing_ok=True)
            last_error = f"corrupt PDF from {url}"
        except Exception as exc:
            last_error = f"{url}: {exc}"

    raise RuntimeError(f"Failed to download valid PDF for {doc_id}: {last_error}")


def extract_pdf_text(pdf_path: Path) -> str:
    """Extract and normalize text across all pages of a PDF using PyMuPDF."""
    pages: list[str] = []
    with pymupdf.open(pdf_path) as doc:
        for page in doc:
            page_text = normalize_text(page.get_text("text"))
            if page_text:
                pages.append(page_text)
    return "\n\n".join(pages)


def _process_one_doc(
    doc_id: str,
    doc_link: str,
    raw_dir: Path,
    parsed_dir: Path,
    overwrite: bool = False,
) -> tuple[str, Path, int]:
    """Download and parse a single document, returning (doc_id, parsed_path, char_count)."""
    parsed_path = parsed_dir / f"{doc_id}.txt"
    if parsed_path.exists() and parsed_path.stat().st_size > 0 and not overwrite:
        return doc_id, parsed_path, len(parsed_path.read_text(encoding="utf-8"))

    pdf_path = download_pdf(doc_id, doc_link, raw_dir=raw_dir)
    text = extract_pdf_text(pdf_path)
    parsed_dir.mkdir(parents=True, exist_ok=True)
    parsed_path.write_text(text, encoding="utf-8")
    return doc_id, parsed_path, len(text)


def ingest_financebench_pdfs(
    raw_dir: Path = RAW_PDF_DIR,
    parsed_dir: Path = PARSED_DOC_DIR,
    max_workers: int = 8,
    overwrite: bool = False,
) -> dict[str, Path]:
    """Download all FinanceBench referenced PDFs and save normalized text files."""
    records = load_financebench_records()
    doc_links: dict[str, str] = {}
    for row in records:
        doc_id = row["doc_name"]
        doc_links.setdefault(doc_id, row.get("doc_link", ""))
        for ev in row.get("evidence", []):
            doc_links.setdefault(ev["doc_name"], row.get("doc_link", ""))

    parsed_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, Path] = {}
    failures: list[tuple[str, str]] = []

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {
            pool.submit(
                _process_one_doc,
                doc_id,
                link,
                raw_dir,
                parsed_dir,
                overwrite,
            ): doc_id
            for doc_id, link in sorted(doc_links.items())
        }
        for fut in as_completed(futures):
            doc_id = futures[fut]
            try:
                _, parsed_path, char_count = fut.result()
                results[doc_id] = parsed_path
                logger.info("Parsed %s (%d chars)", doc_id, char_count)
            except Exception as exc:
                failures.append((doc_id, str(exc)))
                logger.error("Failed %s: %s", doc_id, exc)

    if failures:
        summary = "; ".join(f"{d}: {err}" for d, err in failures)
        raise RuntimeError(f"Failed to ingest {len(failures)} PDF(s): {summary}")

    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parsed = ingest_financebench_pdfs()
    print(f"Successfully parsed {len(parsed)} documents into {PARSED_DOC_DIR}")
