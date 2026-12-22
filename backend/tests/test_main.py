from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_trip_returns_stops():
    response = client.post(
        "/trips",
        json={"destination": 300, "miles_left": 150, "full_range": 250},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["minutes"] == 362
    assert [stop["name"] for stop in data["stops"]] == ["A", "D"]


def test_impossible_trip_returns_404():
    response = client.post(
        "/trips",
        json={"destination": 500, "miles_left": 150, "full_range": 250},
    )
    assert response.status_code == 404


def test_negative_destination_returns_422():
    response = client.post(
        "/trips",
        json={"destination": -5, "miles_left": 150, "full_range": 250},
    )
    assert response.status_code == 422
