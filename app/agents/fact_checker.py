from app.agents.base import call_llm

SYSTEM = (
    "You are a fact-checker. Compare the post against the research notes. "
    "Remove or soften any claim not supported by the notes. "
    "Return only the corrected, publish-ready post."
)

def fact_checker_agent(state):
    user = f"Research notes:\n{state['research_notes']}\n\nPost:\n{state['edited_draft']}"
    text, m = call_llm("fact_checker", SYSTEM, user, temperature=0.0)
    return {"final_post": text, "metrics": [m]}