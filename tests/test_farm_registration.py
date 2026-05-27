import pytest
from fastapi.testclient import TestClient

from app.main import app, farmers_db

client = TestClient(app)

VALID_PAYLOAD = {
    "farmer_name": "Kwame Mensah",
    "farmer_id": "NG-1234567890",
    "latitude": 6.5,
    "longitude": 3.3,
    "farm_size_hectares": 5.0,
    "commodity": "cocoa",
    "agent_id": "AGENT-001",
    "submitted_at": "2024-01-15T10:30:00",
}


@pytest.fixture(autouse=True)
def clear_db():
    farmers_db.clear()
    yield
    farmers_db.clear()


def test_successful_registration():
    response = client.post("/api/v1/farms/register", json=VALID_PAYLOAD)

    assert response.status_code == 201
    body = response.json()
    assert "farm_id" in body
    assert body["passport_status"] == "PENDING"
    assert "created_at" in body
    assert body["data"]["farmer_id"] == VALID_PAYLOAD["farmer_id"]


def test_duplicate_detection():
    client.post("/api/v1/farms/register", json=VALID_PAYLOAD)
    response = client.post("/api/v1/farms/register", json=VALID_PAYLOAD)

    assert response.status_code == 409
    assert "already registered" in response.json()["detail"]


def test_invalid_gps_coordinates():
    bad_payload = {**VALID_PAYLOAD, "latitude": 999.0, "farmer_id": "NG-0000000001"}
    response = client.post("/api/v1/farms/register", json=bad_payload)

    assert response.status_code == 422
    body = response.json()
    assert body["detail"].startswith("Validation failed")
    assert any(error["field"] == "latitude" for error in body["errors"])


def test_invalid_commodity_type():
    bad_payload = {**VALID_PAYLOAD, "commodity": "wheat", "farmer_id": "NG-0000000002"}
    response = client.post("/api/v1/farms/register", json=bad_payload)

    assert response.status_code == 422
    body = response.json()
    assert any(error["field"] == "commodity" for error in body["errors"])


def test_missing_required_fields():
    incomplete_payload = {"farmer_name": "Test"}
    response = client.post("/api/v1/farms/register", json=incomplete_payload)

    assert response.status_code == 422
    body = response.json()
    missing_fields = {error["field"] for error in body["errors"]}
    assert "farmer_id" in missing_fields
    assert "latitude" in missing_fields
