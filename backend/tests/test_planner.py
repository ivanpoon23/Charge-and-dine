from planner import Charger, plan_trip


chargers = [
    Charger("A", 60),
    Charger("B", 110),
    Charger("C", 130),
    Charger("D", 210),
]
def test_impossible_trip():
    # your turn
    assert plan_trip(chargers, 500, 150, 250) is None

def test_stops_at_farthest_chargers():
    stops = plan_trip(chargers, 300, 150, 250)
    assert [s.name for s in stops] == ["B", "D"]


def test_keeps_charge_above_80_percent():
    far_apart = [Charger("X", 40), Charger("Y", 205)]
    stops = plan_trip(far_apart, 350, 250, 250)
    assert [s.name for s in stops] == ["X", "Y"]
    
def test_no_stops_needed():
    assert plan_trip(chargers, 100, 150, 250) == []
    