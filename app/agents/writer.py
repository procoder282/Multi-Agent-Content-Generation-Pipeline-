from app.agents.base import call_llm

SYSTEM = (
    "You are a LinkedIn content writer. Using ONLY the research notes, write an "
    "engaging post: a strong hook line, short paragraphs, one clear takeaway, "
    "and a closing question. Max 200 words. No more than 3 hashtags."
)

def writer_agent(state):
    user = f"Topic: {state['topic']}\n\nResearch notes:\n{state['research_notes']}"
    text, m = call_llm("writer", SYSTEM, user, temperature=0.7)
    return {"draft": text, "metrics": [m]}