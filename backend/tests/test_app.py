import json

from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.models.prediction import PredictionLog
from tests.test_predict import SAMPLE_FEATURES, _get_token


def test_root_is_operational(client: TestClient):
    response = client.get("/")
    assert response.status_code == 200
    assert "operational" in response.json()["message"]


def test_model_info_requires_auth(client: TestClient):
    assert client.get("/api/model-info").status_code == 401


def test_sample_transaction_has_all_features(client: TestClient):
    token = _get_token(client)
    response = client.get(
        "/api/sample-transaction", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert set(SAMPLE_FEATURES) <= set(response.json())


def test_prediction_is_written_to_incident_log(client: TestClient, session: Session):
    token = _get_token(client)
    response = client.post(
        "/api/predict",
        json={"features": SAMPLE_FEATURES},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200

    logs = session.exec(select(PredictionLog)).all()
    assert len(logs) == 1
    assert logs[0].user_id is not None
    assert json.loads(logs[0].features_json)["Amount"] == SAMPLE_FEATURES["Amount"]
    assert logs[0].is_fraud == response.json()["is_fraud"]


def test_invalid_token_is_rejected(client: TestClient):
    response = client.post(
        "/api/predict",
        json={"features": SAMPLE_FEATURES},
        headers={"Authorization": "Bearer not-a-real-token"},
    )
    assert response.status_code == 401
