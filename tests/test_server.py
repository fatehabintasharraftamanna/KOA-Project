"""Flask route checks with a stub inference adapter (no model download needed)."""
import importlib.util
from io import BytesIO
from pathlib import Path
import sys
import types

import pytest
from werkzeug.security import generate_password_hash


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def service(monkeypatch, tmp_path):
    fake = types.ModuleType("inference")
    fake.InvalidImageError = type("InvalidImageError", (ValueError,), {})
    fake.available = lambda: True
    fake.last_path = None

    def predict(path):
        fake.last_path = path
        return {
            "probs": [0.1, 0.1, 0.4, 0.3, 0.1],
            "inverted": False,
            "original": "original-data",
            "heatmap": "heatmap-data",
        }

    fake.predict = predict
    monkeypatch.syspath_prepend(str(ROOT / "app"))
    monkeypatch.setitem(sys.modules, "inference", fake)
    monkeypatch.setenv("KOA_APP_USERNAME", "researcher")
    monkeypatch.setenv("KOA_APP_PASSWORD_HASH", generate_password_hash("correct horse battery"))
    monkeypatch.setenv("KOA_SESSION_SECRET", "test-session-secret")
    monkeypatch.setenv("KOA_DATABASE_PATH", str(tmp_path / "private" / "test-history.sqlite3"))

    name = "koa_server_under_test"
    spec = importlib.util.spec_from_file_location(name, ROOT / "app" / "server.py")
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, module)
    spec.loader.exec_module(module)
    module.app.config.update(TESTING=True, MAX_CONTENT_LENGTH=1024 * 1024)
    module._login_attempts.clear()
    return module, fake, module.app.test_client()


def _login(client, username="researcher", password="correct horse battery"):
    return client.post("/login", json={"username": username, "password": password})


def test_public_page_and_auth_status(service):
    _module, _fake, client = service
    assert client.get("/").status_code == 200
    response = client.get("/auth/status")
    assert response.status_code == 200
    assert response.json == {"authenticated": False, "configured": True, "role": None}


def test_protected_routes_require_login(service):
    _module, _fake, client = service
    assert client.get("/status").status_code == 401
    assert client.post("/predict").status_code == 401
    assert client.post("/analysis-batches", json={"expected_count": 1}).status_code == 401
    assert client.get("/history/summary").status_code == 401


def test_login_and_permission_gate(service):
    _module, _fake, client = service
    assert _login(client, password="wrong").status_code == 401
    assert _login(client).status_code == 200
    assert client.get("/status").json == {"ready": True, "history_enabled": True}
    with client.session_transaction() as stored:
        stored["role"] = "viewer"
    assert client.get("/status").status_code == 403


def test_predict_validates_and_removes_temporary_upload(service):
    _module, fake, client = service
    _login(client)
    assert client.post("/predict").status_code == 400

    response = client.post(
        "/predict",
        data={"image": (BytesIO(b"image bytes"), "sample.txt", "text/plain")},
    )
    assert response.status_code == 415

    response = client.post(
        "/predict",
        data={"image": (BytesIO(b"image bytes"), "knee.png", "image/png")},
    )
    assert response.status_code == 200
    assert response.json["grade"] == 2
    assert response.json["oa_probability"] == pytest.approx(0.8)
    assert not Path(fake.last_path).exists()


def test_login_rate_limit(service):
    _module, _fake, client = service
    for _ in range(5):
        assert _login(client, password="wrong").status_code == 401
    limited = _login(client, password="correct horse battery")
    assert limited.status_code == 429
    assert "Retry-After" in limited.headers


def test_oversized_request_returns_json_413(service):
    _module, _fake, client = service
    _login(client)
    response = client.post(
        "/predict",
        data={"image": (BytesIO(b"x" * (1024 * 1024 + 1)), "knee.png", "image/png")},
    )
    assert response.status_code == 413
    assert response.json["code"] == "UPLOAD_TOO_LARGE"


def test_analysis_batch_history_and_delete(service):
    module, _fake, client = service
    module.database.apply_migrations()
    assert [row["version"] for row in module.database.migration_status()] == [1, 2]
    _login(client)
    created = client.post("/analysis-batches", json={"expected_count": 2})
    assert created.status_code == 201
    batch_id = created.json["batch_id"]

    predicted = client.post(
        "/predict",
        data={
            "image": (BytesIO(b"image bytes"), "private-person-name.png", "image/png"),
            "batch_id": batch_id,
            "item_index": "1",
        },
    )
    assert predicted.status_code == 200
    completed = client.post(f"/analysis-batches/{batch_id}/complete", json={"failure_count": 1})
    assert completed.json["status"] == "partial"

    history = client.get("/history")
    assert history.status_code == 200
    item = history.json["items"][0]
    assert item["id"] == batch_id
    assert item["status"] == "partial"
    assert item["succeeded"] == 1
    assert item["predictions"][0]["predicted_grade"] == 2
    assert "private-person-name.png" not in history.get_data(as_text=True)
    assert "original" not in item["predictions"][0]
    summary = client.get("/history/summary").json
    assert summary["prediction_count"] == 1
    assert summary["grade_counts"]["2"] == 1
    assert not module.database.delete_batch(batch_id, "someone-else")

    assert client.delete(f"/history/{batch_id}").json == {"deleted": True}
    assert client.get("/history").json["items"] == []


def test_unconfigured_auth_blocks_login_and_protected_routes(service, monkeypatch):
    module, _fake, client = service
    monkeypatch.setattr(module, "AUTH_CONFIGURED", False)
    assert _login(client).status_code == 503
    assert client.get("/status").status_code == 503
