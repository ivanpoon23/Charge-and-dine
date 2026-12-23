from meals import fastest_trip_with_meal
from planner import Charger

chargers = [
    Charger("A", 60),
    Charger("B", 110),
    Charger("C", 130),
    Charger("D", 210),
]


def test_eats_while_charging():
    minutes, stops, meal = fastest_trip_with_meal(chargers, 300, 150, 250, 90, 150)
    assert minutes == 365
    assert [stop.name for stop in stops] == ["B", "D"]
    assert meal.name == "B"

def test_no_meal_fits():
    result = fastest_trip_with_meal(chargers, 300, 150, 250, 0, 30)
    assert result is None
    
def test_no_meal_fits():
    assert fastest_trip_with_meal(chargers, 300, 150, 250, 0, 30) is None