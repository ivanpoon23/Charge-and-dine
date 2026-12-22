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

chargers = [
    Charger("A", 60),
    Charger("B", 110),
    Charger("C", 130),
    Charger("D", 210),
]

print(reachable_chargers(chargers, 0, 150))
print(reachable_chargers(chargers, 110, 200))