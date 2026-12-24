import chargers
from planner import Charger

STOPS = [Charger("A", 60), Charger("B", 110), Charger("C", 130), Charger("D", 210)]


def plan(monkeypatch, meal_after):
    monkeypatch.setattr(chargers, "fetch_route", lambda start, end: ([(-120, 36), (-119, 36)], 300))
    monkeypatch.setattr(chargers, "fetch_stations", lambda: [])
    monkeypatch.setattr(chargers, "chargers_on_route", lambda *args: STOPS)
    return chargers.plan_real_trip(None, None, 150, 250, meal_after)


def test_trip_includes_meal(monkeypatch):
    trip = plan(monkeypatch, 90)
    assert trip["meal"].name == "B"
    assert trip["meal_delay"] == 3  # 365 minutes with a meal, 362 without


def test_skips_meal_that_takes_too_long(monkeypatch):
    trip = plan(monkeypatch, 1000)
    assert trip["meal"] is None
    assert trip["minutes"] == 362


def test_no_meal_requested(monkeypatch):
    trip = plan(monkeypatch, None)
    assert trip["meal"] is None
    assert trip["meal_delay"] is None


def test_stop_times_add_up_to_the_trip_time(monkeypatch):
    for meal_after in (None, 90, 200):
        trip = plan(monkeypatch, meal_after)
        last = trip["stops"][-1]
        minutes = last["arrive_after"] + last["stay_minutes"] + trip["miles"] - last["mile"]
        assert minutes == trip["minutes"]


def test_stay_is_as_long_as_the_meal(monkeypatch):
    stop = plan(monkeypatch, 90)["stops"][0]
    assert stop["name"] == "B"
    assert stop["arrive_after"] == 110
    assert stop["stay_minutes"] == 40
