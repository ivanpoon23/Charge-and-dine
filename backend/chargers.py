import time
from meals import fastest_trip_with_meal
from planner import Charger, fastest_trip_dijkstra
from routes import distance_miles, fetch_route, fill_gaps, miles_along
from stations import fetch_stations, max_power_kw

MEAL_WINDOW = 60     # start eating within an hour of the time you asked for
MAX_MEAL_DELAY = 60  # a meal can add at most this many minutes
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


def might_be_near(location, points, max_miles_off):
    """Quick check using every 20th point, about 5 miles apart."""
    return any(
        distance_miles(location, point) <= max_miles_off + 5
        for point in points[::20]
    )
    
def chargers_on_route(stations, points, miles, max_miles_off=2):
    chargers = []
    for station in stations:
        power = min(max_power_kw(station), CAR_MAX_KW)
        if power == 0:
            continue  # power not listed
        location = (station["longitude"], station["latitude"])
        if not might_be_near(location, points, max_miles_off):
            continue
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


def plan_real_trip(start, end, miles_left, full_range, meal_after=None):
    """start and end are (longitude, latitude). Return None if impossible."""
    route, total = fetch_route(start, end)
    points = fill_gaps(route)
    miles = miles_along(points)
    chargers = chargers_on_route(fetch_stations(), points, miles)

    fastest = fastest_trip_dijkstra(chargers, total, miles_left, full_range)
    if fastest is None:
        return None
    minutes, stops = fastest
    meal = None
    meal_delay = None

    if meal_after is not None:
        with_meal = fastest_trip_with_meal(
            chargers, total, miles_left, full_range,
            meal_after, meal_after + MEAL_WINDOW,
        )
        if with_meal is not None and with_meal[0] - minutes <= MAX_MEAL_DELAY:
            meal_delay = with_meal[0] - minutes  # before minutes is replaced below
            minutes, stops, meal = with_meal

    return {
        "minutes": minutes,
        "miles": total,
        "stops": stops,
        "meal": meal,
        "meal_delay": meal_delay,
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