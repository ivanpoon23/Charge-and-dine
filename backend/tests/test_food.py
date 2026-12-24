import httpx
import pytest

import food


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"elements": [
            {"lat": 37.005, "lon": -121, "tags": {"name": "Far Tacos", "cuisine": "mexican"}},
            {"center": {"lat": 37.001, "lon": -121}, "tags": {"name": "Near Cafe"}},
        ]}


def test_food_is_sorted_by_walk(monkeypatch):
    monkeypatch.setattr(food, "ask_overpass", lambda query: FakeResponse().json()["elements"])
    places = food.food_near(37, -121)
    assert [place["name"] for place in places] == ["Near Cafe", "Far Tacos"]
    assert places[0]["cuisine"] == ""
    
def test_tries_backup_server(monkeypatch):
    calls = []

    def fake_post(url, **kwargs):
        calls.append(url)
        if len(calls) == 1:
            raise httpx.ConnectError("busy")
        return FakeResponse()

    monkeypatch.setattr(food.httpx, "post", fake_post)
    assert len(food.food_near(37.002, -121)) == 2
    assert calls == food.FOOD_URLS


def test_all_servers_down(monkeypatch):
    def fail(*args, **kwargs):
        raise httpx.ConnectError("busy")

    monkeypatch.setattr(food.httpx, "post", fail)
    with pytest.raises(httpx.HTTPError):
        food.food_near(39, -121)

def test_uses_saved_food(monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("should not contact the food service")

    monkeypatch.setattr(food.httpx, "post", fail)
    monkeypatch.setitem(food.SAVED_FOOD, food.food_key(40, -121), [{"name": "Saved Cafe"}])
    assert food.food_near(40, -121) == [{"name": "Saved Cafe"}]
