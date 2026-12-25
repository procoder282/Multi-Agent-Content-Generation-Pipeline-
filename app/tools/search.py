import time
from ddgs import DDGS

def web_search(query: str, max_results: int = 4, retries: int = 2) -> list[dict]:
    """Return [{'title', 'url', 'snippet'}]; [] if search fails (never raises)."""
    for attempt in range(retries + 1):
        try:
            hits = DDGS().text(query, max_results=max_results)
            return [
                {"title": h.get("title", ""), "url": h.get("href", ""),
                 "snippet": h.get("body", "")}
                for h in hits
            ]
        except Exception as err:
            if attempt == retries:
                print(f"[search-fail] {query!r}: {err}")
                return []
            time.sleep(2 * (attempt + 1))
    return []