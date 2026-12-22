from dataclasses import dataclass


@dataclass
class Charger:
    name: str
    mile:float

def usable_miles(miles_left: float) -> float:
    return miles_left * 0.8

def reachable_chargers(chargers, position, miles_left):
    reachable = []
    for charger in chargers:
        if charger.mile > position and charger.mile <= position + usable_miles(miles_left):
            reachable.append(charger)
    return reachable
def pick_next_stop(chargers, position, miles_left):
    options = reachable_chargers(chargers, position, miles_left)
    if not options:
        return None
    return max(options, key=lambda charger: charger.mile)  
def plan_trip(chargers, destination, miles_left, full_range):
    position = 0
    stops = []
    while position + usable_miles(miles_left) < destination:
        stop = pick_next_stop(chargers, position, miles_left)
        if stop is None:
            return None
        stops.append(stop)
        miles_on_arrival = miles_left - (stop.mile - position)
        miles_left = max(miles_on_arrival, full_range * 0.8)
        position = stop.mile
    return stops  

chargers = [
    Charger("A", 60),
    Charger("B", 110),
    Charger("C", 130),
    Charger("D", 210),
]

print(plan_trip(chargers, 300, 150, 250))  # B, then D
print(plan_trip(chargers, 100, 150, 250))  # []
print(plan_trip(chargers, 500, 150, 250))  # None