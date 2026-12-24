import json
from functools import lru_cache
from pathlib import Path

import httpx

from routes import distance_miles

FOOD_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
HEADERS = {"User-Agent": "ChargeAndDine/1.0 (+https://github.com/ivanpoon23/Charge-and-dine)"}

FOOD_FILE = Path(__file__).parent / "food_data.json"
SAVED_FOOD = json.loads(FOOD_FILE.read_text()) if FOOD_FILE.exists() else {}


def ask_overpass(query, timeout=15):
    """Try each server in turn. Raise httpx.HTTPError if they all fail."""
    for url in FOOD_URLS:
        try:
            response = httpx.post(url, data={"data": query}, headers=HEADERS, timeout=timeout)
            response.raise_for_status()
            data = response.json()
            if "remark" not in data:
                return data["elements"]
            problem = data["remark"]  # the server gave up partway through
        except (httpx.HTTPError, ValueError) as error:
            problem = repr(error)
        print(f"Food search failed at {url}: {problem}", flush=True)
    raise httpx.HTTPError("All food servers failed")


def food_key(latitude, longitude):
    return f"{latitude:.5f},{longitude:.5f}"


def nearby_places(elements, latitude, longitude):
    """Turn raw map data into a list of places, closest first."""
    places = []
    for item in elements:
        spot = item.get("center", item)  # buildings have a "center"
        miles = distance_miles((longitude, latitude), (spot["lon"], spot["lat"]))
        if miles > 0.5:
            continue
        places.append({
            "name": item["tags"]["name"],
            "cuisine": item["tags"].get("cuisine", "").replace("_", " "),
            "walk_minutes": round(miles * 20),  # 3 mph = 20 minutes per mile
        })
    return sorted(places, key=lambda place: place["walk_minutes"])


@lru_cache(maxsize=500)
def food_near(latitude, longitude):
    """Use saved results if we have them, otherwise ask the food service."""
    saved = SAVED_FOOD.get(food_key(latitude, longitude))
    if saved is not None:
        return saved
    query = f"""
    [out:json][timeout:10];
    nwr(around:800,{latitude},{longitude})
      ["amenity"~"^(restaurant|fast_food|cafe)$"]["name"];
    out center;
    """
    return nearby_places(ask_overpass(query), latitude, longitude)
