import os
from math import asin, ceil, cos, radians, sin, sqrt

import httpx
from dotenv import load_dotenv

load_dotenv()

ROUTE_URL = "https://api.heigit.org/openrouteservice/v2/directions/driving-car/geojson"
METERS_PER_MILE = 1609.34


def fetch_route(start, end):
    """start and end are (longitude, latitude)."""
    response = httpx.post(
        ROUTE_URL,
        json={"coordinates": [start, end]},
        headers={"Authorization": os.environ["ORS_API_KEY"]},
        timeout=60,
    )
    response.raise_for_status()
    route = response.json()["features"][0]
    miles = route["properties"]["summary"]["distance"] / METERS_PER_MILE
    return route["geometry"]["coordinates"], miles


def distance_miles(a, b):
    """Straight-line distance between two (longitude, latitude) points."""
    lon1, lat1, lon2, lat2 = map(radians, (a[0], a[1], b[0], b[1]))
    h = (sin((lat2 - lat1) / 2) ** 2
         + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2)
    return 2 * 3959 * asin(sqrt(h))


def miles_along(points):
    """How many miles into the route each point is."""
    miles = [0]
    for previous, current in zip(points, points[1:]):
        miles.append(miles[-1] + distance_miles(previous, current))
    return miles

def fill_gaps(points, max_gap=0.25):
    """Add points so none are more than max_gap miles apart."""
    filled = [points[0]]
    for previous, current in zip(points, points[1:]):
        pieces = ceil(distance_miles(previous, current) / max_gap)
        for i in range(1, pieces + 1):
            fraction = i / pieces
            lon = previous[0] + (current[0] - previous[0]) * fraction
            lat = previous[1] + (current[1] - previous[1]) * fraction
            filled.append((lon, lat))
    return filled


if __name__ == "__main__":
    san_francisco = (-122.4194, 37.7749)
    los_angeles = (-118.2437, 34.0522)
    points, total = fetch_route(san_francisco, los_angeles)
    print(len(points), "points")
    print("API says:", round(total, 1), "miles")
    print("We say:  ", round(miles_along(points)[-1], 1), "miles")