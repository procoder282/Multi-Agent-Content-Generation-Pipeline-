from langgraph.graph import StateGraph, START, END
from app.state import PipelineState
from app.agents.researcher import researcher_agent
from app.agents.writer import writer_agent
from app.agents.editor import editor_agent
from app.agents.fact_checker import fact_checker_agent

def build_linear_graph():
    g = StateGraph(PipelineState)
    g.add_node("researcher", researcher_agent)
    g.add_node("writer", writer_agent)
    g.add_node("editor", editor_agent)
    g.add_node("fact_checker", fact_checker_agent)

    g.add_edge(START, "researcher")
    g.add_edge("researcher", "writer")
    g.add_edge("writer", "editor")
    g.add_edge("editor", "fact_checker")
    g.add_edge("fact_checker", END)
    return g.compile()