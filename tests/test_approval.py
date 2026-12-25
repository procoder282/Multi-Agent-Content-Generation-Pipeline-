from langgraph.types import Command
from app.graphs import approval

INIT = {"topic": "t", "metrics": [], "revision_count": 0}

def _cfg(tid):
    return {"configurable": {"thread_id": tid}}

def test_pauses_then_approves(fake_agents):
    g, cfg = approval.build_approval_graph(), _cfg("a")
    g.invoke(dict(INIT), cfg)
    assert g.get_state(cfg).next == ("human_approval",)        # paused, nothing published
    out = g.invoke(Command(resume={"approved": True}), cfg)
    assert out["human_approved"] is True
    assert g.get_state(cfg).next == ()

def test_rejection_revises_with_feedback_then_cap_ends(fake_agents):
    g, cfg = approval.build_approval_graph(), _cfg("b")
    g.invoke(dict(INIT), cfg)
    g.invoke(Command(resume={"approved": False, "feedback": "shorter"}), cfg)
    assert g.get_state(cfg).next == ("human_approval",)        # revised, paused again
    assert fake_agents["writer"] == 2
    assert any("shorter" in i for i in fake_agents["issues"][1])   # feedback reached the Writer
    out = g.invoke(Command(resume={"approved": False, "feedback": "no"}), cfg)
    assert g.get_state(cfg).next == ()                          # human-round cap reached
    assert out["human_approved"] is False
    assert fake_agents["writer"] == 2