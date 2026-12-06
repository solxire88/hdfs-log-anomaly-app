from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "model": "heuristic-v1"}


def test_predict_flags_error_lines() -> None:
    response = client.post(
        "/api/predict",
        json={"lines": ["INFO transfer started", "ERROR transfer failed"]},
    )
    assert response.status_code == 200

    body = response.json()
    assert body["is_anomaly"] is True
    assert body["score"] > 0.5
    assert body["model"] == "heuristic-v1"
    assert body["reasons"] == ["1 error-like line(s)"]


def test_predict_allows_normal_lines() -> None:
    response = client.post(
        "/api/predict",
        json={"lines": ["INFO transfer started", "INFO transfer completed"]},
    )
    assert response.status_code == 200

    body = response.json()
    assert body["is_anomaly"] is False
    assert body["score"] < 0.5


def test_predict_rejects_blank_input() -> None:
    response = client.post("/api/predict", json={"lines": ["   ", ""]})
    assert response.status_code == 422
