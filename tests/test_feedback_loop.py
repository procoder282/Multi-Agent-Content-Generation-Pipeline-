from app.graphs import feedback

def _patch(monkeypatch, approve_on):
    calls = {"writer": 0, "reviewer": 0}

    monkeypatch.setattr(feedback, "researcher_agent",
                        lambda s: {"research_notes": "n", "metrics": []})

    def writer(s):
        calls["writer"] += 1
        return {"draft": f"draft{calls['writer']}", "metrics": []}

    def editor(s):
        return {"edited_draft": s["draft"], "metrics": []}

    def reviewer(s):
        calls["reviewer"] += 1
        ok = approve_on is not None and calls["reviewer"] >= approve_on
        return {"approved": ok, "issues": [] if ok else ["bad claim"],
                "final_post": s["edited_draft"],
                "revision_count": s.get("revision_count", 0) + 1, "metrics": []}

    monkeypatch.setattr(feedback, "writer_agent", writer)
    monkeypatch.setattr(feedback, "editor_agent", editor)
    monkeypatch.setattr(feedback, "reviewer_agent", reviewer)
    return calls

def test_rejects_then_approves(monkeypatch):
    calls = _patch(monkeypatch, approve_on=3)
    out = feedback.build_feedback_graph().invoke(
        {"topic": "t", "metrics": [], "revision_count": 0})
    assert out["approved"] is True
    assert out["revision_count"] == 3 and calls["writer"] == 3

def test_round_cap_stops_endless_rejection(monkeypatch):
    calls = _patch(monkeypatch, approve_on=None)   # always rejects
    out = feedback.build_feedback_graph().invoke(
        {"topic": "t", "metrics": [], "revision_count": 0})
    assert out["approved"] is False
    assert out["revision_count"] == feedback.MAX_ROUNDS
    assert calls["writer"] == feedback.MAX_ROUNDS