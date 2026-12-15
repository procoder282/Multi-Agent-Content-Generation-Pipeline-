from app.agents.base import call_llm

SYSTEM = "You write engaging, accurate LinkedIn posts (max 200 words, max 3 hashtags)."

def run_baseline(topic: str):
    text, m = call_llm("baseline", SYSTEM, f"Write a LinkedIn post about: {topic}", 0.7)
    return {"topic": topic, "final_post": text, "metrics": [m]}