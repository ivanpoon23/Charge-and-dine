from functools import lru_cache

import httpx

from routes import distance_miles

FOOD_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
HEADERS = {"User-Agent": "ChargeAndDine/1.0 (+https://github.com/ivanpoon23/Charge-and-dine)"}

def ask_overpass(query):
    """Try each server in turn. Raise httpx.HTTPError if they all fail."""
    for url in FOOD_URLS:
        try:
            response = httpx.post(url, data={"data": query}, headers=HEADERS, timeout=15)
            response.raise_for_status()
            data = response.json()
            if "remark" not in data:
                return data["elements"]
            problem = data["remark"]  # the server gave up partway through
        except (httpx.HTTPError, ValueError) as error:
            problem = repr(error)
        print(f"Food search failed at {url}: {problem}", flush=True)
    raise httpx.HTTPError("All food servers failed")

@lru_cache(maxsize=500)
def food_near(latitude, longitude):
    """Return places to eat within 800 meters, closest first."""
    query = f"""
    [out:json][timeout:25];
    nwr(around:800,{latitude},{longitude})
      ["amenity"~"^(restaurant|fast_food|cafe)$"]["name"];
    out center;
    """

    places = []
    for item in ask_overpass(query):
        spot = item.get("center", item)  # buildings have a "center"
        miles = distance_miles((longitude, latitude), (spot["lon"], spot["lat"]))
        places.append({
            "name": item["tags"]["name"],
            "cuisine": item["tags"].get("cuisine", "").replace("_", " "),
            "walk_minutes": round(miles * 20),  # 3 mph = 20 minutes per mile
        })
    return sorted(places, key=lambda p: p["walk_minutes"])