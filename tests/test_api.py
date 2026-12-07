"""Tests unitaires et d'intégration pour l'API Flask."""

import sys
from pathlib import Path

import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from api.app import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_index_page(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Prediction" in res.data or b"Immobilier" in res.data


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "ok"
    assert data["model_loaded"] is True


def test_model_info_endpoint(client):
    res = client.get("/api/model-info")
    assert res.status_code == 200
    data = res.get_json()
    assert "metrics" in data
    assert "RMSE" in data["metrics"]
    assert len(data["features"]) == 8


def test_predict_valid_payload(client):
    payload = {
        "MedInc": 5.2,
        "HouseAge": 25,
        "AveRooms": 6.1,
        "AveBedrms": 1.05,
        "Population": 1200,
        "AveOccup": 2.8,
        "Latitude": 37.77,
        "Longitude": -122.42,
    }
    res = client.post("/api/predict", json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert "prediction" in data
    assert data["prediction"] > 0
    assert data["predicted_price_usd"] > 0
    assert data["formatted_price_usd"].startswith("$")


def test_predict_missing_field(client):
    payload = {"MedInc": 3.5}
    res = client.post("/api/predict", json=payload)
    assert res.status_code == 400
    data = res.get_json()
    assert "missing_fields" in data


def test_predict_out_of_range_and_invalid_type(client):
    payload = {
        "MedInc": -5,
        "HouseAge": 25,
        "AveRooms": 6.1,
        "AveBedrms": 1.05,
        "Population": 1200,
        "AveOccup": 2.8,
        "Latitude": "abc",
        "Longitude": -122.42,
    }
    res = client.post("/api/predict", json=payload)
    assert res.status_code == 400
    data = res.get_json()
    assert "details" in data
    assert len(data["details"]) == 2
