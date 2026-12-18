"""Oracle-context baseline evaluation using only gold evidence spans."""

from __future__ import annotations

import json
import logging
import os
import re
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import requests
from dotenv import load_dotenv

from src.ingestion.parse_pdfs import PARSED_DOC_DIR
from src.schemas import BenchmarkQuery

logger = logging.getLogger(__name__)

BENCHMARK_PATH = Path("data/benchmark_v1.jsonl")
ORACLE_OUTPUT_PATH = Path("artifacts/oracle_baseline.jsonl")

_ABSTENTION_PATTERNS = (
    r"\babstain\b",
    r"\binsufficient information\b",
    r"\bnot enough information\b",
    r"\bcannot be determined\b",
    r"\bcan't be determined\b",
    r"\bnot provided in the (?:given |provided )?context\b",
    r"\bdoes not contain (?:the )?(?:information|data|answer)\b",
    r"\bno information available\b",
)

GeneratorFn = Callable[[str, str], tuple[str, float]]


@dataclass
class LLMConfig:
    """Resolved LLM provider configuration."""

    provider: str
    model: str
    api_key: str = ""
    base_url: str = ""


def _build_provider_config(
    chosen_provider: str,
    chosen_model: str | None = None,
) -> LLMConfig:
    if chosen_provider == "groq":
        api_key = os.getenv("GROQ_API_KEY", "")
        if not api_key:
            raise RuntimeError("GROQ_API_KEY is required when provider='groq'")
        return LLMConfig(
            provider="groq",
            model=chosen_model or os.getenv("TRACERAG_MODEL", "llama-3.3-70b-versatile"),
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1/chat/completions",
        )

    if chosen_provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY", "")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required when provider='openai'")
        return LLMConfig(
            provider="openai",
            model=chosen_model or os.getenv("TRACERAG_MODEL", "gpt-4o-mini"),
            api_key=api_key,
            base_url=os.getenv(
                "OPENAI_BASE_URL", "https://api.openai.com/v1/chat/completions"
            ),
        )

    if chosen_provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY", "")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY or GOOGLE_API_KEY is required for provider='gemini'"
            )
        return LLMConfig(
            provider="gemini",
            model=chosen_model or os.getenv("TRACERAG_MODEL", "gemini-3.5-flash-lite"),
            api_key=api_key,
        )

    if chosen_provider == "ollama":
        resolved_model = (chosen_model or os.getenv("OLLAMA_MODEL", "")).strip()
        if not resolved_model:
            raise RuntimeError(
                "OLLAMA_MODEL must be set in .env or the environment when using Ollama."
            )
        return LLMConfig(
            provider="ollama",
            model=resolved_model,
            base_url=os.getenv(
                "OLLAMA_BASE_URL", "http://localhost:11434/v1/chat/completions"
            ),
        )

    raise ValueError(f"Unsupported LLM provider: {chosen_provider}")


def resolve_llm_config(
    provider: str | None = None,
    model: str | None = None,
) -> LLMConfig:
    """Resolve an LLM provider and model from arguments or environment variables."""
    load_dotenv()

    chosen_provider = (provider or os.getenv("TRACERAG_LLM_PROVIDER", "")).strip().lower()
    if not chosen_provider:
        if os.getenv("GROQ_API_KEY"):
            chosen_provider = "groq"
        elif os.getenv("OPENAI_API_KEY"):
            chosen_provider = "openai"
        elif os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"):
            chosen_provider = "gemini"
        elif os.getenv("OLLAMA_MODEL"):
            chosen_provider = "ollama"
        else:
            raise RuntimeError(
                "No LLM credentials found. Set one of GROQ_API_KEY, OPENAI_API_KEY, "
                "GEMINI_API_KEY (or GOOGLE_API_KEY), or OLLAMA_MODEL in .env or the environment."
            )

    return _build_provider_config(chosen_provider, model)


def resolve_generator_config(
    provider: str | None = None,
    model: str | None = None,
) -> LLMConfig:
    """Resolve the generator LLM config (defaults to local Ollama via OLLAMA_MODEL)."""
    load_dotenv()
    chosen_provider = (
        provider
        or os.getenv("GENERATOR_PROVIDER")
        or os.getenv("TRACERAG_LLM_PROVIDER")
        or "ollama"
    ).strip().lower()
    if chosen_provider == "ollama":
        chosen_model = model or os.getenv("OLLAMA_MODEL") or os.getenv("GENERATOR_MODEL")
    else:
        chosen_model = model or os.getenv("GENERATOR_MODEL")
    return _build_provider_config(chosen_provider, chosen_model)


def _model_family(model_name: str) -> str:
    low = model_name.lower().strip()
    for family in ("gemma", "qwen", "llama", "gemini", "gpt", "claude", "mistral", "deepseek"):
        if family in low:
            return family
    return low.split(":")[0].split("-")[0]


def resolve_judge_config(
    provider: str | None = None,
    model: str | None = None,
    *,
    generator_config: LLMConfig | None = None,
) -> LLMConfig:
    """Resolve the cross-family API judge config (``gemini``, ``groq``, or ``openai``)."""
    load_dotenv()
    chosen_provider = (provider or os.getenv("JUDGE_PROVIDER", "")).strip().lower()
    if not chosen_provider:
        if os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"):
            chosen_provider = "gemini"
        elif os.getenv("GROQ_API_KEY"):
            chosen_provider = "groq"
        elif os.getenv("OPENAI_API_KEY"):
            chosen_provider = "openai"
        else:
            raise RuntimeError(
                "No Judge API credentials found. Set JUDGE_PROVIDER and one of "
                "GEMINI_API_KEY, GROQ_API_KEY, or OPENAI_API_KEY in .env or the environment."
            )

    if chosen_provider not in {"gemini", "groq", "openai"}:
        raise ValueError(
            f"JUDGE_PROVIDER must be one of gemini, groq, openai; got {chosen_provider!r}"
        )

    default_judge_models = {
        "gemini": "gemini-3.5-flash-lite",
        "groq": "llama-3.3-70b-versatile",
        "openai": "gpt-4o-mini",
    }
    chosen_model = (
        model or os.getenv("JUDGE_MODEL") or default_judge_models[chosen_provider]
    ).strip()
    judge_cfg = _build_provider_config(chosen_provider, chosen_model)

    if generator_config is not None:
        if _model_family(judge_cfg.model) == _model_family(generator_config.model):
            raise ValueError(
                f"Judge model '{judge_cfg.model}' shares model family with generator "
                f"'{generator_config.model}'. Choose a cross-family judge model."
            )

    return judge_cfg


def _post_with_retry(
    url: str,
    *,
    headers: dict[str, str],
    payload: dict,
    timeout: int = 300,
    max_retries: int = 10,
) -> requests.Response:
    """POST JSON with bounded exponential backoff on HTTP 429/5xx and transient timeouts."""
    clean_url = url.split("?")[0]
    for attempt in range(max_retries):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as exc:
            if attempt == max_retries - 1:
                raise
            wait_s = min(2.0**attempt, 60.0)
            logger.warning(
                "Transient network/timeout error from %s (%s); retrying in %.1fs (attempt %d/%d)",
                clean_url,
                exc,
                wait_s,
                attempt + 1,
                max_retries,
            )
            time.sleep(wait_s)
            continue
        if resp.status_code == 429 and (
            resp.headers.get("x-ratelimit-remaining-requests") == "0"
            or "requests per day" in resp.text.lower()
        ):
            reset_in = resp.headers.get("x-ratelimit-reset-requests", "daily limit")
            raise RuntimeError(
                f"Daily request quota exhausted on {clean_url} ({reset_in}). "
                "Checkpointed progress has been saved."
            )
        if resp.status_code not in {429, 500, 502, 503, 504} or attempt == max_retries - 1:
            if not resp.ok:
                raise RuntimeError(
                    f"HTTP {resp.status_code} from {clean_url}: {resp.text[:300]}"
                )
            return resp
        retry_after = resp.headers.get("Retry-After")
        if retry_after and retry_after.replace(".", "", 1).isdigit():
            wait_s = float(retry_after)
        else:
            wait_s = 2.0 ** (attempt + 1)
        wait_s = min(wait_s, 65.0)
        logger.warning(
            "Transient HTTP %d from %s; retrying in %.1fs (attempt %d/%d)",
            resp.status_code,
            clean_url,
            wait_s,
            attempt + 1,
            max_retries,
        )
        time.sleep(wait_s)
    raise RuntimeError("Unreachable retry state")


def make_generator(config: LLMConfig) -> GeneratorFn:
    """Create a timed ``(system_prompt, user_prompt) -> (text, latency_ms)`` callable."""

    def _call(system_prompt: str, user_prompt: str) -> tuple[str, float]:
        t0 = time.perf_counter()
        if config.provider in {"groq", "openai", "ollama"}:
            headers = {"Content-Type": "application/json"}
            if config.api_key:
                headers["Authorization"] = f"Bearer {config.api_key}"
            payload: dict = {
                "model": config.model,
                "temperature": 0.0,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            }
            if config.provider == "ollama":
                payload["seed"] = 42
            resp = _post_with_retry(config.base_url, headers=headers, payload=payload)
            text = resp.json()["choices"][0]["message"]["content"].strip()
        elif config.provider == "gemini":
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{config.model}:generateContent"
            )
            headers = {
                "Content-Type": "application/json",
                "x-goog-api-key": config.api_key,
            }
            payload = {
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                "generationConfig": {"temperature": 0.0},
            }
            resp = _post_with_retry(url, headers=headers, payload=payload)
            candidates = resp.json().get("candidates", [])
            parts = candidates[0]["content"]["parts"] if candidates else []
            text = "".join(p.get("text", "") for p in parts).strip()
        else:
            raise ValueError(f"Unsupported provider: {config.provider}")

        latency_ms = (time.perf_counter() - t0) * 1000.0
        return text, latency_ms

    return _call


def load_benchmark(benchmark_path: Path = BENCHMARK_PATH) -> list[BenchmarkQuery]:
    """Load ``BenchmarkQuery`` records from a JSONL file."""
    queries: list[BenchmarkQuery] = []
    with benchmark_path.open("r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if stripped:
                queries.append(BenchmarkQuery.model_validate_json(stripped))
    return queries


def extract_oracle_context(
    query: BenchmarkQuery,
    parsed_dir: Path = PARSED_DOC_DIR,
    doc_cache: dict[str, str] | None = None,
) -> str:
    """Assemble oracle context exclusively from ``query.gold_spans``."""
    if not query.gold_spans:
        return ""

    cache = doc_cache if doc_cache is not None else {}
    excerpts: list[str] = []
    for idx, span in enumerate(query.gold_spans, start=1):
        if span.doc_id not in cache:
            doc_path = parsed_dir / f"{span.doc_id}.txt"
            if not doc_path.exists():
                raise FileNotFoundError(f"Missing parsed document for {span.doc_id}: {doc_path}")
            cache[span.doc_id] = doc_path.read_text(encoding="utf-8")
        doc_text = cache[span.doc_id]
        snippet = doc_text[span.start_char : span.end_char].strip()
        excerpts.append(
            f"[Evidence {idx} | {span.doc_id} chars {span.start_char}-{span.end_char}]\n{snippet}"
        )
    return "\n\n".join(excerpts)


def is_abstention(text: str) -> bool:
    """Return True if the model output explicitly abstains."""
    lowered = text.lower().strip()
    if not lowered:
        return True
    return any(re.search(pat, lowered) for pat in _ABSTENTION_PATTERNS)


def _extract_numbers(text: str) -> list[float]:
    cleaned = text.replace(",", "")
    matches = re.findall(r"[-+]?\d*\.?\d+", cleaned)
    nums: list[float] = []
    for m in matches:
        try:
            nums.append(float(m))
        except ValueError:
            continue
    return nums


def _normalize_ans(text: str) -> str:
    return re.sub(r"[^a-z0-9.%]+", " ", text.lower()).strip()


def grade_oracle_answer(
    query: BenchmarkQuery,
    prediction: str,
    judge_fn: GeneratorFn | None = None,
) -> tuple[bool, bool, str]:
    """Grade prediction -> (abstained, oracle_correct, judge_method)."""
    abstained = is_abstention(prediction)
    if not query.is_answerable:
        return abstained, abstained, "abstention_rule"

    if abstained:
        return True, False, "abstention_rule"

    norm_gold = _normalize_ans(query.answer)
    norm_pred = _normalize_ans(prediction)
    if norm_gold and norm_gold in norm_pred:
        return False, True, "normalized_match"

    gold_nums = _extract_numbers(query.answer)
    pred_nums = _extract_numbers(prediction)
    if len(gold_nums) == 1 and pred_nums:
        g_val = abs(gold_nums[0])
        for p_val in pred_nums:
            p_abs = abs(p_val)
            if g_val == 0 and p_abs == 0:
                return False, True, "numeric_match"
            if g_val > 0 and abs(p_abs - g_val) / g_val <= 0.015:
                return False, True, "numeric_match"

    if judge_fn is not None:
        judge_sys = (
            "You are a strict financial QA grader. Compare the predicted answer against the "
            "reference answer for the given question. Respond with ONLY 'CORRECT' or 'INCORRECT'."
        )
        judge_user = (
            f"Question: {query.question}\n"
            f"Reference Answer: {query.answer}\n"
            f"Predicted Answer: {prediction}\n\n"
            "Does the predicted answer match the reference answer (allowing equivalent units, "
            "rounding, or concise phrasing)?"
        )
        verdict, _ = judge_fn(judge_sys, judge_user)
        is_ok = verdict.strip().upper().startswith("CORRECT")
        return False, is_ok, "llm_judge"

    return False, False, "deterministic_miss"


def judge_rag_output(
    query: BenchmarkQuery,
    prediction: str,
    judge_fn: GeneratorFn | None = None,
) -> tuple[bool, bool, str]:
    """Use cross-family LLM judge for ``rag_abstained`` and ``rag_correct``."""
    if judge_fn is None:
        return grade_oracle_answer(query, prediction, judge_fn=None)

    stripped = prediction.strip()
    if (
        not stripped
        or (
            stripped.upper().startswith("ABSTAIN:")
            and len(stripped) <= 200
            and not re.search(r"\d", stripped)
        )
    ):
        return True, (not query.is_answerable), "abstention_rule"

    if not query.is_answerable:
        judge_sys = (
            "You are evaluating whether a financial QA model properly abstained on an "
            "unanswerable question (i.e. stated that the provided context does not contain "
            "the required information rather than guessing or fabricating numbers). "
            "Respond with ONLY 'ABSTAINED: YES' or 'ABSTAINED: NO'."
        )
        judge_user = (
            f"Unanswerable Question: {query.question}\n"
            f"Model Answer: {prediction}\n\n"
            "Did the model abstain without fabricating an answer?"
        )
        verdict, _ = judge_fn(judge_sys, judge_user)
        abstained = "YES" in verdict.upper() or is_abstention(prediction)
        return abstained, abstained, "llm_judge"

    judge_sys = (
        "You are a strict financial QA grader. Given a question, reference answer, and "
        "model answer, determine two things:\n"
        "1. ABSTAINED: YES if the model refused or abstained due to insufficient info, else NO.\n"
        "2. VERDICT: CORRECT if the model answer matches the reference answer (allowing "
        "equivalent units, scaling like $1577.00 vs $1,577 million, or concise phrasing), "
        "else INCORRECT. If ABSTAINED is YES, VERDICT must be INCORRECT.\n"
        "Respond with exactly two lines:\n"
        "ABSTAINED: <YES|NO>\n"
        "VERDICT: <CORRECT|INCORRECT>"
    )
    judge_user = (
        f"Question: {query.question}\n"
        f"Reference Answer: {query.answer}\n"
        f"Model Answer: {prediction}"
    )
    raw_verdict, _ = judge_fn(judge_sys, judge_user)
    upper = raw_verdict.upper()

    abst_match = re.search(r"ABSTAINED\s*:\s*(YES|NO)", upper)
    abstained = (abst_match.group(1) == "YES") if abst_match else is_abstention(prediction)

    if abstained:
        return True, False, "llm_judge"

    verd_match = re.search(r"VERDICT\s*:\s*(CORRECT|INCORRECT)", upper)
    if verd_match:
        correct = verd_match.group(1) == "CORRECT"
    else:
        correct = "CORRECT" in upper and "INCORRECT" not in upper
    return False, correct, "llm_judge"


def build_oracle_prompts(question: str, context: str) -> tuple[str, str]:
    """Construct strict grounded QA prompts for the oracle baseline."""
    system_prompt = (
        "You are a financial analyst answering questions strictly from the provided filing "
        "excerpts. Do not use outside knowledge. If the provided context does not contain "
        "sufficient information to answer the question, respond starting with "
        "'ABSTAIN: Insufficient information in the provided context.'"
    )
    ctx_block = context if context else "(No filing context provided.)"
    user_prompt = f"Context:\n{ctx_block}\n\nQuestion: {question}\nAnswer:"
    return system_prompt, user_prompt


def run_oracle_baseline(
    benchmark_path: Path = BENCHMARK_PATH,
    parsed_dir: Path = PARSED_DOC_DIR,
    output_path: Path = ORACLE_OUTPUT_PATH,
    generator: GeneratorFn | None = None,
    judge_fn: GeneratorFn | None = None,
    limit: int | None = None,
    resume: bool = True,
) -> list[dict]:
    """Run the Oracle-context baseline over ``benchmark_v1.jsonl`` and write JSONL results."""
    if generator is None:
        gen_config = resolve_generator_config()
        generator = make_generator(gen_config)
        if judge_fn is None:
            judge_config = resolve_judge_config(generator_config=gen_config)
            judge_fn = make_generator(judge_config)

    queries = load_benchmark(benchmark_path)
    if limit is not None:
        queries = queries[:limit]

    doc_cache: dict[str, str] = {}
    records: list[dict] = []
    completed_ids: set[str] = set()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if resume and output_path.exists():
        with output_path.open("r", encoding="utf-8") as existing_f:
            for line in existing_f:
                if line.strip():
                    rec = json.loads(line)
                    records.append(rec)
                    completed_ids.add(rec["query_id"])
        if completed_ids:
            logger.info("Resuming oracle baseline: %d queries already done", len(completed_ids))

    mode = "a" if (resume and output_path.exists()) else "w"
    with output_path.open(mode, encoding="utf-8") as out_f:
        for idx, query in enumerate(queries, start=1):
            if query.query_id in completed_ids:
                continue
            context = extract_oracle_context(query, parsed_dir=parsed_dir, doc_cache=doc_cache)
            sys_prompt, user_prompt = build_oracle_prompts(query.question, context)
            prediction, latency_ms = generator(sys_prompt, user_prompt)
            abstained, oracle_correct, judge_method = judge_rag_output(
                query, prediction, judge_fn=judge_fn
            )
            record = {
                "query_id": query.query_id,
                "is_answerable": query.is_answerable,
                "question": query.question,
                "gold_answer": query.answer,
                "oracle_context_chars": len(context),
                "oracle_prediction": prediction,
                "oracle_abstained": abstained,
                "oracle_correct": oracle_correct,
                "judge_method": judge_method,
                "t_generate_ms": round(latency_ms, 2),
            }
            out_f.write(json.dumps(record) + "\n")
            out_f.flush()
            records.append(record)
            if idx % 20 == 0 or idx == len(queries):
                logger.info("Oracle baseline progress: %d/%d queries", idx, len(queries))

    return records


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    results = run_oracle_baseline()
    ans_results = [r for r in results if r["is_answerable"]]
    ans_acc = (
        sum(1 for r in ans_results if r["oracle_correct"]) / len(ans_results)
        if ans_results
        else 0.0
    )
    print(
        f"Oracle baseline complete: {len(results)} queries saved to {ORACLE_OUTPUT_PATH} "
        f"(answerable accuracy: {ans_acc:.1%})"
    )
