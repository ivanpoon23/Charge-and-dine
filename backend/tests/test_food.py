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
    monkeypatch.setattr(food.httpx, "post", lambda *args, **kwargs: FakeResponse())
    places = food.food_near(37, -121)
    assert [place["name"] for place in places] == ["Near Cafe", "Far Tacos"]
    assert places[0]["cuisine"] == ""