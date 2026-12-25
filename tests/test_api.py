from fastapi.testclient import TestClient
from app import api
from app.graphs import approval

def test_full_flow(fake_agents, monkeypatch):
    monkeypatch.setattr(api, "graph", approval.build_approval_graph())
    c = TestClient(api.app)

    r = c.post("/posts", json={"topic": "test topic"})
    assert r.status_code == 200 and r.json()["status"] == "awaiting_approval"
    assert r.json()["sources"] == ["https://a.com"]
    tid = r.json()["thread_id"]

    r2 = c.post(f"/posts/{tid}/decision", json={"approved": True})
    assert r2.json()["status"] == "approved"
    assert c.post(f"/posts/{tid}/decision", json={"approved": True}).status_code == 409
    assert c.get("/posts/nope").status_code == 404
    assert c.post("/posts", json={"topic": "x"}).status_code == 422