def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "index_loaded" in data
    assert "num_documents" in data
    assert "embedding_model" in data
    assert "llm_model" in data


def test_ask_empty_question(client):
    resp = client.post("/ask", json={"question": ""})
    assert resp.status_code == 422


def test_ask_too_short_question(client):
    resp = client.post("/ask", json={"question": "ab"})
    assert resp.status_code == 422


def test_ask_missing_body(client):
    resp = client.post("/ask")
    assert resp.status_code == 422


def test_openapi_docs(client):
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
    data = resp.json()
    assert "/ask" in data["paths"]
    assert "/rebuild" in data["paths"]
    assert "/health" in data["paths"]
