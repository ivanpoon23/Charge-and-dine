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
            chargers.append(Charger(station["station_name"], mile, power * MILES_PER_KWH / 60))
    return sorted(chargers, key=lambda charger: charger.mile)


if __name__ == "__main__":
    points, total = fetch_route((-122.4194, 37.7749), (-118.2437, 34.0522))
    points = fill_gaps(points)
    miles = miles_along(points)
    gaps = [b - a for a, b in zip(miles, miles[1:])]
    print("Largest gap between points:", round(max(gaps), 2), "miles")

    chargers = chargers_on_route(fetch_stations(), points, miles)
    print(len(chargers), "chargers near the route")

    result = fastest_trip_dijkstra(chargers, total, 150, 250)
    if result is None:
        print("No possible trip")
    else:
        minutes, stops = result
        print("Total:", round(minutes), "minutes")
        for stop in stops:
            print(f"  mile {stop.mile:.0f}: {stop.name}")