from app.agents.base import call_llm

SYSTEM = (
    "You are a strict editor. Improve clarity, tone and flow of the LinkedIn "
    "draft. Remove fluff and clichés. Keep the facts unchanged. "
    "Return only the edited post."
)

def editor_agent(state):
    text, m = call_llm("editor", SYSTEM, state["draft"])
    return {"edited_draft": text, "metrics": [m]}