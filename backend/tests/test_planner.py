from planner import Charger, fastest_trip, fastest_trip_dijkstra, plan_trip, trip_minutes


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

def test_fast_charger_beats_farther_one():
    fast = Charger("Fast", 100, 10)
    slow = Charger("Slow", 110, 1)
    assert trip_minutes([fast], 250, 150, 250) == 270
    assert trip_minutes([slow], 250, 150, 250) == 415
    
def test_avoids_pointless_stops():
    minutes, stops = fastest_trip(chargers, 300, 150, 250)
    assert minutes == 362   
    assert len(stops) == 2
    
def test_dijkstra_matches_recursion():
    for destination in [100, 250, 300, 500]:
        slow = fastest_trip(chargers, destination, 150, 250)
        fast = fastest_trip_dijkstra(chargers, destination, 150, 250)
        assert fast == slow