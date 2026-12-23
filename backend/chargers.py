import time
from planner import Charger, fastest_trip_dijkstra
from routes import distance_miles, fetch_route, fill_gaps, miles_along
from stations import fetch_stations, max_power_kw

MILES_PER_KWH = 3.5  # typical EV efficiency
CAR_MAX_KW = 150     # fastest your car can charge


def nearest_point(location, points, miles):
    """Return (distance from the route, mile along the route)."""
    best_distance = float("inf")
    best_mile = 0
    for point, mile in zip(points, miles):
        distance = distance_miles(location, point)
        if distance < best_distance:
            best_distance = distance
            best_mile = mile
    return best_distance, best_mile


def chargers_on_route(stations, points, miles, max_miles_off=2):
    chargers = []
    for station in stations:
        power = min(max_power_kw(station), CAR_MAX_KW)
        if power == 0:
            continue  # power not listed
        location = (station["longitude"], station["latitude"])
        distance, mile = nearest_point(location, points, miles)
        if distance <= max_miles_off:
            chargers.append(Charger(
                station["station_name"],
                mile,
                power * MILES_PER_KWH / 60,
                station["longitude"],
                station["latitude"],
            ))
    return sorted(chargers, key=lambda charger: charger.mile)


def plan_real_trip(start, end, miles_left, full_range):
    """start and end are (longitude, latitude). Return None if impossible."""
    route, total = fetch_route(start, end)
    points = fill_gaps(route)
    miles = miles_along(points)
    chargers = chargers_on_route(fetch_stations(), points, miles)
    result = fastest_trip_dijkstra(chargers, total, miles_left, full_range)
    if result is None:
        return None
    minutes, stops = result
    return {
        "minutes": minutes,
        "miles": total,
        "stops": stops,
        "route": route,
    }


if __name__ == "__main__":

    for attempt in (1, 2):
        began = time.time()
        trip = plan_real_trip((-122.4194, 37.7749), (-118.2437, 34.0522), 150, 250)
        print(f"Attempt {attempt}: {time.time() - began:.1f} seconds")
    print(round(trip["minutes"]), "minutes")
    for stop in trip["stops"]:
        print(f"  mile {stop.mile:.0f}: {stop.name} ({stop.latitude}, {stop.longitude})")