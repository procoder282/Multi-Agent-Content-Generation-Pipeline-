import time
from urllib.parse import urlparse

from app.agents.base import call_llm
from app.tools.search import web_search

SYSTEM = (
    "You are a research agent. You receive numbered search snippets [S1], [S2], ... "
    "Write 5-7 concise bullet points for a LinkedIn post on the topic. "
    "Use ONLY facts explicitly stated in the snippets. Never add numbers, names, "
    "or claims from your own memory. End each bullet with (source: domain). "
    "If the snippets lack specifics, write qualitative points and invent no figures."
)

BLOCKED_HOSTS = ("reddit.com", "quora.com", "facebook.com", "instagram.com",
                 "youtube.com", "pinterest.com", "twitter.com", "x.com")

def _allowed(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return False          # drops relative redirect links like /go/v1/...
    host = parsed.netloc.lower()
    return not any(host == b or host.endswith("." + b) for b in BLOCKED_HOSTS)

def _queries(topic: str) -> list[str]:
    return [topic, f"{topic} statistics data report", f"{topic} survey study"]

def grounded_researcher_agent(state):
    topic = state["topic"]
    started, t0 = time.time(), time.perf_counter()

    seen, sources = set(), []
    for q in _queries(topic):
        for hit in web_search(q, max_results=4):
            if hit["url"] and hit["snippet"] and hit["url"] not in seen and _allowed(hit["url"]):
                seen.add(hit["url"])
                sources.append(hit)
    sources = sources[:8]

    search_metric = {
        "agent": "search", "started_at": round(started, 2),
        "latency_s": round(time.perf_counter() - t0, 2),
        "retries": 0, "retry_wait_s": 0,
        "input_tokens": 0, "output_tokens": 0, "total_tokens": 0,
    }

    if sources:
        evidence = "\n\n".join(
            f"[S{i}] {s['title']} ({urlparse(s['url']).netloc})\n{s['snippet']}"
            for i, s in enumerate(sources, 1)
        )
        user = f"Topic: {topic}\n\nSnippets:\n{evidence}"
    else:
        user = (f"Topic: {topic}\n\nNo sources were found. Write qualitative "
                "bullet points only, with no numbers, statistics or named reports.")

    text, m = call_llm("grounded_researcher", SYSTEM, user, temperature=0.2)
    return {"research_notes": text, "sources": sources, "metrics": [search_metric, m]}