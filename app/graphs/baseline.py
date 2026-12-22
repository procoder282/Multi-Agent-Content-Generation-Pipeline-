from app.agents.base import call_llm

SYSTEM = (
    "You are a LinkedIn content writer. Write an engaging, accurate post: "
    "a strong hook line, short paragraphs, one clear takeaway, and a closing question. "
    "Max 200 words. No more than 3 hashtags."
)

def run_baseline(topic: str):
    text, m = call_llm("baseline", SYSTEM, f"Write a LinkedIn post about: {topic}", 0.7)
    return {"topic": topic, "final_post": text, "metrics": [m]}