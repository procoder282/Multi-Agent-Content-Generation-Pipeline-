from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

from app.state import PipelineState
from app.agents.grounded_researcher import grounded_researcher_agent
from app.agents.writer import writer_agent
from app.agents.editor import editor_agent
from app.agents.reviewer import reviewer_agent
from app.graphs.feedback import MAX_ROUNDS

MAX_HUMAN_ROUNDS = 2

def human_approval(state):
    # One interrupt per node, with no side effects before it: the node re-runs on resume.
    decision = interrupt({
        "post": state.get("final_post", ""),
        "sources": [s["url"] for s in state.get("sources", [])],
        "reviewer_approved": state.get("approved"),
        "reviewer_issues": state.get("issues", []),
    })
    if decision.get("approved"):
        return {"human_approved": True}
    note = (decision.get("feedback") or "Rejected by human reviewer").strip()
    return {
        "human_approved": False,
        "issues": [f"Human reviewer: {note}"],      # the Writer reads this on revision
        "human_rounds": state.get("human_rounds", 0) + 1,
        "revision_count": 0,                        # fresh reviewer rounds after a human rejection
    }

def route_after_review(state):
    if state.get("approved") or state.get("revision_count", 0) >= MAX_ROUNDS:
        return "human_approval"
    return "writer"

def route_after_human(state):
    if state.get("human_approved") or state.get("human_rounds", 0) >= MAX_HUMAN_ROUNDS:
        return END
    return "writer"

def build_approval_graph(researcher=None, checkpointer=None):
    g = StateGraph(PipelineState)
    g.add_node("researcher", researcher or grounded_researcher_agent)
    g.add_node("writer", writer_agent)
    g.add_node("editor", editor_agent)
    g.add_node("reviewer", reviewer_agent)
    g.add_node("human_approval", human_approval)

    g.add_edge(START, "researcher")
    g.add_edge("researcher", "writer")
    g.add_edge("writer", "editor")
    g.add_edge("editor", "reviewer")
    g.add_conditional_edges("reviewer", route_after_review,
                            {"human_approval": "human_approval", "writer": "writer"})
    g.add_conditional_edges("human_approval", route_after_human, {END: END, "writer": "writer"})
    return g.compile(checkpointer=checkpointer or MemorySaver())

"""
Two things to note. After the Reviewer loop ends, the human always sees the post, 
even if the Reviewer never approved it. 
The payload includes the reviewer's status and issues, so the human knows. 
And agents are looked up when the graph is built, not at import, so the tests can swap them for fakes.
"""