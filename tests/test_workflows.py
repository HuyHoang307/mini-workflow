"""Tests for the workflows router."""

from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert "message" in body
    assert body["docs"] == "/docs"


def test_create_and_get_workflow(client: TestClient) -> None:
    payload = {"name": "My workflow", "description": "Test workflow"}
    create_resp = client.post("/workflows/", json=payload)
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["name"] == "My workflow"
    assert created["status"] == "pending"
    workflow_id = created["id"]

    get_resp = client.get(f"/workflows/{workflow_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == workflow_id


def test_list_workflows(client: TestClient) -> None:
    for i in range(3):
        client.post("/workflows/", json={"name": f"Workflow {i}"})

    response = client.get("/workflows/")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_get_missing_workflow_returns_404(client: TestClient) -> None:
    response = client.get("/workflows/9999")
    assert response.status_code == 404


def test_delete_workflow(client: TestClient) -> None:
    create_resp = client.post("/workflows/", json={"name": "To delete"})
    workflow_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/workflows/{workflow_id}")
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/workflows/{workflow_id}")
    assert get_resp.status_code == 404
