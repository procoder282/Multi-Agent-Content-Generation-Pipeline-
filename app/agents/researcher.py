from app.agents.base import call_llm

SYSTEM = (
    "You are a research agent. Given a topic, produce 5-7 concise, factual "
    "bullet points a LinkedIn post could be built on. Include concrete facts, "
    "examples or numbers. Do not invent statistics; say 'unverified' if unsure."
)

def researcher_agent(state):
    text, m = call_llm("researcher", SYSTEM, f"Topic: {state['topic']}")
    return {"research_notes": text, "metrics": [m]}