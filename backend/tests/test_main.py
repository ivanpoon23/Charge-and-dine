import httpx
from fastapi.testclient import TestClient

import main
from planner import Charger

client = TestClient(main.app)

TRIP = {
    "start": {"latitude": 37.7749, "longitude": -122.4194},
    "end": {"latitude": 34.0522, "longitude": -118.2437},
    "miles_left": 150,
    "full_range": 250,
}


def test_trip_returns_stops(monkeypatch):
    def fake_plan(start, end, miles_left, full_range, meal_after):
        assert start == (-122.4194, 37.7749)
        return {"minutes": 424, "miles": 381, "stops": [Charger("Gustine", 110)], "route": []}

    monkeypatch.setattr(main, "plan_real_trip", fake_plan)
    response = client.post("/trips", json=TRIP)
    assert response.status_code == 200
    assert response.json()["stops"][0]["name"] == "Gustine"


def test_impossible_trip_returns_404(monkeypatch):
    monkeypatch.setattr(main, "plan_real_trip", lambda *args: None)
    assert client.post("/trips", json=TRIP).status_code == 404


def test_service_failure_returns_502(monkeypatch):
    def fail(*args):
        raise httpx.ConnectError("down")

    monkeypatch.setattr(main, "plan_real_trip", fail)
    assert client.post("/trips", json=TRIP).status_code == 502

def test_bad_latitude_returns_422():
    bad_trip = TRIP | {"start": {"latitude": 200, "longitude": -122}}
    response = client.post("/trips", json=bad_trip)
    assert response.status_code == 422
