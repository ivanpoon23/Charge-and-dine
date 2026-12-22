from dataclasses import dataclass
import heapq

STOP_MINUTES = 5
@dataclass(order=True)
class Charger:
    name: str
    mile:float
    miles_per_min: float = 5.0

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

def trip_minutes(stops, destination, miles_left, full_range):
    position = 0
    minutes = destination  # at 60 mph, 1 mile takes 1 minute
    for stop in stops:
        miles_on_arrival = miles_left - (stop.mile - position)
        charged_to = max(miles_on_arrival, full_range * 0.8)
        charging_time = (charged_to - miles_on_arrival) / stop.miles_per_min + STOP_MINUTES
        minutes += charging_time
        miles_left = charged_to
        position = stop.mile
    return minutes

def fastest_trip(chargers, destination, miles_left, full_range, position=0):
    if position + usable_miles(miles_left) >= destination:
        return destination - position, []

    best = None
    for stop in reachable_chargers(chargers, position, miles_left):
        drive_time = stop.mile - position
        miles_on_arrival = miles_left - drive_time 
        charged_to = max(miles_on_arrival, full_range * 0.8)
        charging_time = (charged_to - miles_on_arrival) / stop.miles_per_min + STOP_MINUTES
        rest = fastest_trip(chargers, destination, charged_to, full_range, stop.mile)
        if rest is None:
            continue
        rest_minutes, rest_stops = rest
        total = drive_time + charging_time + rest_minutes
        if best is None or total < best[0]:
            best = (total, [stop] + rest_stops)
    return best

def fastest_trip_dijkstra(chargers, destination, miles_left, full_range):
    queue = [(0, 0, miles_left, [])]  # minutes, position, miles_left, stops
    visited = set()
    while queue:
        minutes, position, miles_left, stops = heapq.heappop(queue)
        if position == destination:
            return minutes, stops
        if (position, miles_left) in visited:
            continue
        visited.add((position, miles_left))

        if position + usable_miles(miles_left) >= destination:
            arrival = minutes + destination - position
            heapq.heappush(queue, (arrival, destination, 0, stops))
            continue

        for stop in reachable_chargers(chargers, position, miles_left):
            # your turn:
            # 1. drive_time, miles_on_arrival, charged_to, charging_time
            #    (same four lines as fastest_trip)
            # 2. new_minutes = minutes + drive_time + charging_time
            # 3. push (new_minutes, stop.mile, charged_to, stops + [stop])
            
            drive_time = stop.mile - position
            miles_on_arrival = miles_left - drive_time
            charged_to = max(miles_on_arrival, full_range * 0.8)
            charging_time = (charged_to - miles_on_arrival) / stop.miles_per_min + STOP_MINUTES
            new_minutes = minutes + drive_time + charging_time
            heapq.heappush(queue, (new_minutes, stop.mile, charged_to, stops + [stop]))
    return None