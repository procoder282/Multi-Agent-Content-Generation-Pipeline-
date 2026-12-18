import random
import time

from app.llm import get_llm

RETRY_DELAYS = [5, 15, 30, 60]   # seconds; one entry per allowed retry
RETRYABLE = ("429", "rate limit", "rate_limit", "timeout", "timed out",
             "503", "502", "overloaded", "connection")

def _retryable(err: Exception) -> bool:
    msg = str(err).lower()
    return any(k in msg for k in RETRYABLE)

def call_llm(agent: str, system: str, user: str,
             temperature: float = 0.3, model: str | None = None):
    llm = get_llm(temperature, model)
    started_at = time.time()
    retries, waited = 0, 0.0

    while True:
        t0 = time.perf_counter()
        try:
            resp = llm.invoke([("system", system), ("human", user)])
            latency = time.perf_counter() - t0
            break
        except Exception as err:
            if retries >= len(RETRY_DELAYS) or not _retryable(err):
                raise
            delay = RETRY_DELAYS[retries] + random.uniform(0, 1)
            print(f"[retry] {agent}: {type(err).__name__}, waiting {delay:.0f}s")
            time.sleep(delay)
            waited += delay
            retries += 1

    usage = getattr(resp, "usage_metadata", None) or {}
    metric = {
        "agent": agent,
        "started_at": round(started_at, 2),
        "latency_s": round(latency, 2),          # the successful call only
        "retries": retries,
        "retry_wait_s": round(waited, 2),        # time spent backing off
        "input_tokens": usage.get("input_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
        "total_tokens": usage.get("total_tokens", 0),
    }
    return resp.content, metric