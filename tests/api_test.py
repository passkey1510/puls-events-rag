"""Functional test script for the RAG API.
Run with: python tests/api_test.py
Requires the API to be running at localhost:8000.
"""

import httpx
import json
import sys

BASE_URL = "http://localhost:8000"


def test_health():
    print("Testing /health ...")
    resp = httpx.get(f"{BASE_URL}/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["index_loaded"] is True
    assert data["num_documents"] > 0
    print(f"  OK — {data['num_documents']} documents indexed")


def test_ask_jazz():
    print("Testing /ask (jazz) ...")
    resp = httpx.post(
        f"{BASE_URL}/ask",
        json={"question": "Quels concerts de jazz sont prevus a Paris ?"},
        timeout=30,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["answer"]) > 0
    assert data["num_contexts_retrieved"] == 5
    assert len(data["sources"]) > 0
    print(f"  OK — answer: {data['answer'][:100]}...")


def test_ask_kids():
    print("Testing /ask (enfants) ...")
    resp = httpx.post(
        f"{BASE_URL}/ask",
        json={"question": "Que faire avec des enfants a Paris ?"},
        timeout=30,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["answer"]) > 0
    print(f"  OK — answer: {data['answer'][:100]}...")


def test_ask_negative():
    print("Testing /ask (negative case — surf) ...")
    resp = httpx.post(
        f"{BASE_URL}/ask",
        json={"question": "Y a-t-il des evenements de surf a Paris ?"},
        timeout=30,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["answer"]) > 0
    print(f"  OK — answer: {data['answer'][:100]}...")


def test_ask_validation():
    print("Testing /ask (empty question — should fail) ...")
    resp = httpx.post(f"{BASE_URL}/ask", json={"question": ""})
    assert resp.status_code == 422
    print("  OK — 422 returned as expected")


def test_swagger():
    print("Testing /openapi.json ...")
    resp = httpx.get(f"{BASE_URL}/openapi.json")
    assert resp.status_code == 200
    data = resp.json()
    assert "/ask" in data["paths"]
    assert "/rebuild" in data["paths"]
    print("  OK — Swagger schema accessible")


if __name__ == "__main__":
    tests = [
        test_health,
        test_ask_jazz,
        test_ask_kids,
        test_ask_negative,
        test_ask_validation,
        test_swagger,
    ]

    passed = 0
    failed = 0

    print("=" * 50)
    print("  PULS-EVENTS RAG API — FUNCTIONAL TESTS")
    print("=" * 50)
    print()

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"  FAILED — {e}")
            failed += 1
        print()

    print("=" * 50)
    print(f"  Results: {passed} passed, {failed} failed")
    print("=" * 50)

    sys.exit(1 if failed else 0)
