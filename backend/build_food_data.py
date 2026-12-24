"""Save food near every Tesla charger in California, using a downloaded map file.

Usage: python build_food_data.py ~/Downloads/california-latest.osm.pbf
"""
import json
import sys
from collections import defaultdict

import osmium
from osmium.filter import IdFilter, TagFilter

from food import FOOD_FILE, food_key, nearby_places
from stations import fetch_stations, max_power_kw

FOOD_TAGS = [("amenity", "restaurant"), ("amenity", "fast_food"), ("amenity", "cafe")]


def read_food(path):
    """Return every named place to eat in the map file."""
    places = []
    buildings = {}  # corner point id -> tags of the buildings that start there
    for item in osmium.FileProcessor(path).with_filter(TagFilter(*FOOD_TAGS)):
        tags = dict(item.tags)
        if "name" not in tags:
            continue
        if item.is_node():
            places.append({"lat": item.lat, "lon": item.lon, "tags": tags})
        elif item.is_way():
            buildings.setdefault(item.nodes[0].ref, []).append(tags)

    # Buildings only list the ids of their corners, so read the file again to find them
    corners = osmium.FileProcessor(path, osmium.osm.NODE).with_filter(IdFilter(buildings))
    for corner in corners:
        for tags in buildings[corner.id]:
            places.append({"lat": corner.lat, "lon": corner.lon, "tags": tags})
    return places


def square(lat, lon):
    """Which map square a point is in. Each is a bit over half a mile wide."""
    return int(lat * 100), int(lon * 100)


def main(path):
    print("Reading the map file, this can take a few minutes...")
    places = read_food(path)
    print(f"Found {len(places)} places to eat")

    squares = defaultdict(list)
    for place in places:
        squares[square(place["lat"], place["lon"])].append(place)

    saved = {}
    for station in fetch_stations():
        if max_power_kw(station) == 0:
            continue
        lat, lon = station["latitude"], station["longitude"]
        row, column = square(lat, lon)
        # Only check this square and the 8 around it
        close = [
            place
            for r in (row - 1, row, row + 1)
            for c in (column - 1, column, column + 1)
            for place in squares.get((r, c), [])
        ]
        saved[food_key(lat, lon)] = nearby_places(close, lat, lon)

    FOOD_FILE.write_text(json.dumps(saved, ensure_ascii=False))
    print(f"Saved food for {len(saved)} chargers")


if __name__ == "__main__":
    main(sys.argv[1])