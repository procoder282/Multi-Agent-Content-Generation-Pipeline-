import pytest
from app.graphs import approval

@pytest.fixture
def fake_agents(monkeypatch):
    calls = {"writer": 0, "issues": []}
    monkeypatch.setattr(approval, "grounded_researcher_agent", lambda s: {
        "research_notes": "n", "metrics": [],
        "sources": [{"title": "T", "url": "https://a.com", "snippet": "s"}]})

    def writer(s):
        calls["writer"] += 1
        calls["issues"].append(s.get("issues"))
        return {"draft": f"draft{calls['writer']}", "metrics": []}

    monkeypatch.setattr(approval, "writer_agent", writer)
    monkeypatch.setattr(approval, "editor_agent",
                        lambda s: {"edited_draft": s["draft"], "metrics": []})
    monkeypatch.setattr(approval, "reviewer_agent", lambda s: {
        "approved": True, "issues": [], "final_post": s["edited_draft"],
        "revision_count": s.get("revision_count", 0) + 1, "metrics": []})
    return calls