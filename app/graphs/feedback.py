from langgraph.graph import StateGraph, START, END
from app.state import PipelineState
from app.agents.researcher import researcher_agent
from app.agents.writer import writer_agent
from app.agents.editor import editor_agent
from app.agents.reviewer import reviewer_agent

MAX_ROUNDS = 3

def route_after_review(state):
    if state.get("approved") or state.get("revision_count", 0) >= MAX_ROUNDS:
        return END
    return "writer"

def build_feedback_graph(researcher=None):
    g = StateGraph(PipelineState)
    g.add_node("researcher", researcher or researcher_agent)  # looked up at call time
    g.add_node("writer", writer_agent)
    g.add_node("editor", editor_agent)
    g.add_node("reviewer", reviewer_agent)

    g.add_edge(START, "researcher")
    g.add_edge("researcher", "writer")
    g.add_edge("writer", "editor")
    g.add_edge("editor", "reviewer")
    g.add_conditional_edges("reviewer", route_after_review, {END: END, "writer": "writer"})
    return g.compile()