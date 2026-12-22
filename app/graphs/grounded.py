from app.agents.grounded_researcher import grounded_researcher_agent
from app.graphs.feedback import build_feedback_graph

def build_grounded_graph():
    # Identical to the feedback pipeline except for the researcher: a clean ablation.
    return build_feedback_graph(researcher=grounded_researcher_agent)