import uuid

from fastapi import FastAPI, HTTPException
from langgraph.types import Command
from pydantic import BaseModel, Field

from app.graphs.approval import build_approval_graph

app = FastAPI(title="Multi-Agent Content Pipeline", version="1.0.0")
graph = build_approval_graph()      # in-memory checkpointer; see limitations in the docs

class CreateRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=200)

class Decision(BaseModel):
    approved: bool
    feedback: str | None = Field(default=None, max_length=500)

def _cfg(thread_id: str):
    return {"configurable": {"thread_id": thread_id}}

def _view(thread_id: str) -> dict:
    snap = graph.get_state(_cfg(thread_id))
    v = snap.values
    if not v:
        raise HTTPException(status_code=404, detail="unknown thread_id")
    if snap.next:
        status = "awaiting_approval"
    elif v.get("human_approved"):
        status = "approved"
    else:
        status = "rejected"
    metrics = v.get("metrics", [])
    return {
        "thread_id": thread_id,
        "status": status,
        "topic": v.get("topic"),
        "post": v.get("final_post"),
        "sources": [s["url"] for s in v.get("sources", [])],
        "reviewer_approved": v.get("approved"),
        "reviewer_issues": v.get("issues", []),
        "human_rounds": v.get("human_rounds", 0),
        "usage": {
            "llm_calls": len([m for m in metrics if m["agent"] != "search"]),
            "total_tokens": sum(m["total_tokens"] for m in metrics),
            "latency_s": round(sum(m["latency_s"] for m in metrics), 2),
        },
    }

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/posts")
def create_post(req: CreateRequest):
    thread_id = uuid.uuid4().hex
    try:
        graph.invoke({"topic": req.topic, "metrics": [], "revision_count": 0}, _cfg(thread_id))
    except Exception as err:
        raise HTTPException(status_code=502, detail=f"generation failed: {err}")
    return _view(thread_id)

@app.get("/posts/{thread_id}")
def get_post(thread_id: str):
    return _view(thread_id)

@app.post("/posts/{thread_id}/decision")
def decide(thread_id: str, d: Decision):
    if _view(thread_id)["status"] != "awaiting_approval":
        raise HTTPException(status_code=409, detail="post is not awaiting approval")
    try:
        graph.invoke(Command(resume={"approved": d.approved, "feedback": d.feedback}),
                     _cfg(thread_id))
    except Exception as err:
        raise HTTPException(status_code=502, detail=f"resume failed: {err}")
    return _view(thread_id)