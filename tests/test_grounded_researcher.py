from app.agents import grounded_researcher as gr

def _fake_call(captured):
    def fake(agent, system, user, temperature=0.3, model=None):
        captured["user"] = user
        return "- fact (source: a.com)", {
            "agent": agent, "latency_s": 0, "retries": 0, "retry_wait_s": 0,
            "input_tokens": 0, "output_tokens": 1, "total_tokens": 1}
    return fake

def test_dedupes_sources_and_builds_evidence(monkeypatch):
    hit = {"title": "T", "url": "https://a.com/x", "snippet": "Fact one."}
    monkeypatch.setattr(gr, "web_search", lambda q, max_results=4: [hit])
    captured = {}
    monkeypatch.setattr(gr, "call_llm", _fake_call(captured))
    out = gr.grounded_researcher_agent({"topic": "t"})
    assert len(out["sources"]) == 1            # same URL from 3 queries -> 1
    assert "[S1]" in captured["user"]
    assert out["metrics"][0]["agent"] == "search"

def test_allowed_rejects_relative_and_blocked_urls():
    assert not gr._allowed("/go/v1/abc")
    assert not gr._allowed("https://www.reddit.com/r/x")
    assert gr._allowed("https://www.weforum.org/x")

def test_no_results_falls_back_to_qualitative(monkeypatch):
    monkeypatch.setattr(gr, "web_search", lambda q, max_results=4: [])
    captured = {}
    monkeypatch.setattr(gr, "call_llm", _fake_call(captured))
    out = gr.grounded_researcher_agent({"topic": "t"})
    assert out["sources"] == []
    assert "No sources were found" in captured["user"]

